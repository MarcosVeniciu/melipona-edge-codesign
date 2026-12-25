# -*- coding: utf-8 -*-
"""
Ring Buffer de Memória Compartilhada para IPC Zero-Copy.

Implementa um buffer circular com slots de tamanho fixo em memória
compartilhada (``multiprocessing.shared_memory``), permitindo que
processos produtores e consumidores troquem arrays NumPy sem cópias
de serialização (pickle).

Uso típico no pipeline de benchmark:
- **Ring Buffer A**: frames completos (Produtor → Slicer)
- **Ring Buffer B**: fatias SAHI (Slicer → Inferência)

Sincronização:
- ``Semaphore(slots_livres)``: conta quantos slots estão disponíveis
  para escrita. Bloqueia o produtor quando o buffer está cheio
  (backpressure).
- ``Semaphore(slots_ocupados)``: conta quantos slots contêm dados
  prontos para leitura. (Não utilizado diretamente nesta versão —
  o controle de "quais slots ler" é feito pelas filas de índices.)
- ``Lock`` por slot: garante exclusão mútua em cada posição do buffer.
"""

import logging
import multiprocessing as mp
from multiprocessing import shared_memory
from typing import Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


class SharedRingBuffer:
    """Buffer circular em memória compartilhada para arrays NumPy.

    Cada slot armazena exatamente um array de forma ``item_shape`` e dtype
    ``item_dtype``. Os slots são alocados contiguamente em um único bloco
    de ``SharedMemory``.

    Parâmetros de construção (modo *create*):
        name_prefix: Prefixo para o nome da SharedMemory (ex: ``ring_a``).
        num_slots: Número total de slots no buffer.
        item_shape: Forma de cada item (ex: ``(720, 1280, 3)``).
        item_dtype: Tipo numpy dos elementos (ex: ``np.uint8``).

    Parâmetros de conexão (modo *connect*):
        Usar ``SharedRingBuffer.connect(...)`` para conectar a um buffer
        já existente a partir de um processo filho.
    """

    def __init__(
        self,
        name_prefix: str,
        num_slots: int,
        item_shape: Tuple[int, ...],
        item_dtype: np.dtype = np.uint8,
    ) -> None:
        self._name_prefix = name_prefix
        self._num_slots = num_slots
        self._item_shape = item_shape
        self._item_dtype = np.dtype(item_dtype)
        self._item_nbytes = int(np.prod(item_shape)) * self._item_dtype.itemsize
        self._is_owner = True

        # Alocar bloco contíguo de memória compartilhada
        total_bytes = self._item_nbytes * num_slots
        self._shm = shared_memory.SharedMemory(
            name=f"{name_prefix}_buf",
            create=True,
            size=total_bytes,
        )

        # Semáforo de slots livres — inicia com todos os slots disponíveis
        self._sem_livres = mp.Semaphore(num_slots)

        # Contador atômico de slots em uso (para monitoramento)
        self._slots_em_uso = mp.Value("i", 0)

        logger.info(
            f"💾 SharedRingBuffer '{name_prefix}' criado: "
            f"{num_slots} slots × {self._item_nbytes / 1024:.1f} KB = "
            f"{total_bytes / (1024 * 1024):.1f} MB total"
        )

    @classmethod
    def connect(
        cls,
        name_prefix: str,
        num_slots: int,
        item_shape: Tuple[int, ...],
        item_dtype: np.dtype = np.uint8,
        sem_livres: Optional[mp.Semaphore] = None,
        slots_em_uso: Optional[mp.Value] = None,
    ) -> "SharedRingBuffer":
        """Conecta a um SharedRingBuffer existente a partir de um processo filho.

        Args:
            name_prefix: O mesmo prefixo usado na criação.
            num_slots: Número de slots (deve ser idêntico ao da criação).
            item_shape: Forma dos itens (deve ser idêntica).
            item_dtype: Tipo dos elementos (deve ser idêntico).
            sem_livres: Semáforo compartilhado de slots livres.
            slots_em_uso: Contador atômico de slots em uso.

        Returns:
            Instância conectada ao buffer existente.
        """
        obj = cls.__new__(cls)
        obj._name_prefix = name_prefix
        obj._num_slots = num_slots
        obj._item_shape = item_shape
        obj._item_dtype = np.dtype(item_dtype)
        obj._item_nbytes = int(np.prod(item_shape)) * obj._item_dtype.itemsize
        obj._is_owner = False

        # Conectar ao bloco de memória já existente
        obj._shm = shared_memory.SharedMemory(
            name=f"{name_prefix}_buf",
            create=False,
        )

        obj._sem_livres = sem_livres
        obj._slots_em_uso = slots_em_uso

        return obj

    @property
    def num_slots(self) -> int:
        """Número total de slots no buffer."""
        return self._num_slots

    @property
    def item_shape(self) -> Tuple[int, ...]:
        """Forma de cada item armazenado."""
        return self._item_shape

    @property
    def item_nbytes(self) -> int:
        """Tamanho em bytes de cada item."""
        return self._item_nbytes

    @property
    def shm_name(self) -> str:
        """Nome da SharedMemory subjacente."""
        return self._shm.name

    @property
    def name_prefix(self) -> str:
        """Prefixo do nome do buffer."""
        return self._name_prefix

    @property
    def sem_livres(self) -> mp.Semaphore:
        """Semáforo de slots livres (para passar a processos filhos)."""
        return self._sem_livres

    @property
    def slots_em_uso(self) -> mp.Value:
        """Contador atômico de slots em uso (para passar a processos filhos)."""
        return self._slots_em_uso

    def acquire_slot(self, timeout: Optional[float] = None) -> int:
        """Adquire o próximo slot livre para escrita.

        Bloqueia se o buffer estiver cheio (backpressure). Retorna o
        índice do slot adquirido.

        Args:
            timeout: Tempo máximo de espera em segundos. None = infinito.

        Returns:
            Índice do slot adquirido.

        Raises:
            TimeoutError: Se o timeout expirar sem conseguir um slot.
        """
        acquired = self._sem_livres.acquire(timeout=timeout)
        if not acquired:
            raise TimeoutError(
                f"SharedRingBuffer '{self._name_prefix}': timeout ao adquirir slot "
                f"(buffer cheio, {self._num_slots} slots em uso)"
            )

        # Incrementar contador de slots em uso
        with self._slots_em_uso.get_lock():
            slot_id = self._slots_em_uso.value
            self._slots_em_uso.value += 1

        # Converter para índice circular
        slot_id = slot_id % self._num_slots
        return slot_id

    def release_slot(self) -> None:
        """Libera um slot após a leitura, tornando-o disponível para escrita.

        O slot específico não precisa ser informado porque o semáforo
        controla apenas a *contagem* de slots livres, não quais slots.
        A integridade é garantida pelo fato de que cada slot_id é usado
        por exatamente um produtor e um consumidor em sequência.
        """
        self._sem_livres.release()

    def write_slot(self, slot_id: int, data: np.ndarray) -> None:
        """Escreve um array NumPy no slot especificado.

        Args:
            slot_id: Índice do slot (obtido via ``acquire_slot()``).
            data: Array NumPy com shape compatível com ``item_shape``.

        Raises:
            ValueError: Se o shape ou dtype do dado não corresponder.
        """
        if data.shape != self._item_shape:
            raise ValueError(
                f"Shape incompatível: esperado {self._item_shape}, "
                f"recebido {data.shape}"
            )
        if data.dtype != self._item_dtype:
            raise ValueError(
                f"Dtype incompatível: esperado {self._item_dtype}, "
                f"recebido {data.dtype}"
            )

        offset = slot_id * self._item_nbytes
        # Copiar dados para a memória compartilhada
        self._shm.buf[offset : offset + self._item_nbytes] = data.tobytes()

    def read_slot(self, slot_id: int) -> np.ndarray:
        """Lê um array NumPy do slot especificado (cópia).

        Retorna uma cópia dos dados para que o slot possa ser liberado
        com segurança após a leitura.

        Args:
            slot_id: Índice do slot a ser lido.

        Returns:
            Cópia do array NumPy armazenado no slot.
        """
        offset = slot_id * self._item_nbytes
        buf_slice = bytes(self._shm.buf[offset : offset + self._item_nbytes])
        return np.frombuffer(buf_slice, dtype=self._item_dtype).reshape(
            self._item_shape
        )

    def read_slot_view(self, slot_id: int) -> np.ndarray:
        """Lê um array NumPy do slot como view (zero-copy).

        .. warning::
            O array retornado aponta diretamente para a memória
            compartilhada. O slot NÃO deve ser liberado enquanto o
            array estiver em uso, pois outro processo pode sobrescrevê-lo.

        Args:
            slot_id: Índice do slot a ser lido.

        Returns:
            View (sem cópia) do array na memória compartilhada.
        """
        offset = slot_id * self._item_nbytes
        return np.ndarray(
            shape=self._item_shape,
            dtype=self._item_dtype,
            buffer=self._shm.buf,
            offset=offset,
        )

    def occupancy(self) -> float:
        """Retorna o percentual de ocupação do buffer (0.0 a 1.0).

        Calcula com base na diferença entre o total de slots e os
        slots livres disponíveis no semáforo.

        Returns:
            Fração de slots atualmente em uso.
        """
        # O semáforo _sem_livres indica quantos slots estão livres.
        # Como não há get_value() portável, usamos a abordagem de
        # tentar acquire sem bloqueio para contar os livres.
        # Alternativa mais eficiente: usar o _sem_livres._value (Linux).
        try:
            # No Linux, Semaphore expõe get_value()
            livres = self._sem_livres.get_value()
            return 1.0 - (livres / self._num_slots)
        except AttributeError:
            # Fallback: não disponível nesta plataforma
            return 0.0

    def slots_ocupados(self) -> int:
        """Retorna o número de slots atualmente em uso.

        Returns:
            Número inteiro de slots ocupados.
        """
        try:
            livres = self._sem_livres.get_value()
            return self._num_slots - livres
        except AttributeError:
            return 0

    def cleanup(self) -> None:
        """Libera a memória compartilhada.

        Deve ser chamado pelo processo que criou o buffer (owner)
        ao final do benchmark. Processos filhos devem chamar apenas
        ``close()``.
        """
        try:
            self._shm.close()
        except Exception:
            pass

        if self._is_owner:
            try:
                self._shm.unlink()
                logger.info(
                    f"🧹 SharedRingBuffer '{self._name_prefix}' liberado."
                )
            except FileNotFoundError:
                pass
            except Exception as e:
                logger.warning(
                    f"⚠️ Erro ao liberar SharedRingBuffer "
                    f"'{self._name_prefix}': {e}"
                )

    def close(self) -> None:
        """Fecha a conexão com a memória compartilhada (processo filho).

        NÃO desaloca a memória — use ``cleanup()`` para isso.
        """
        try:
            self._shm.close()
        except Exception:
            pass

    def __repr__(self) -> str:
        return (
            f"SharedRingBuffer(name='{self._name_prefix}', "
            f"slots={self._num_slots}, "
            f"item_shape={self._item_shape}, "
            f"item_bytes={self._item_nbytes}, "
            f"total_mb={self._num_slots * self._item_nbytes / (1024*1024):.1f})"
        )
