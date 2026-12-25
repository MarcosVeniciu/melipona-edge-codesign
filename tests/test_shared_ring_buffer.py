# -*- coding: utf-8 -*-
"""
Testes unitários para o SharedRingBuffer.

Valida:
- Alocação e liberação correta de slots
- Escrita e leitura de arrays NumPy com dados corretos
- Backpressure (bloqueio quando cheio)
- Leitura/escrita entre processos separados
- Limpeza sem vazamento de memória
- Métricas de ocupação
"""

import multiprocessing as mp
import time

import numpy as np
import pytest

from src.benchmark.shared_ring_buffer import SharedRingBuffer


class TestSharedRingBufferBasico:
    """Testes básicos de criação, escrita e leitura."""

    def test_criacao_e_propriedades(self):
        """Verifica que o buffer é criado com as propriedades corretas."""
        rb = SharedRingBuffer(
            name_prefix="test_props",
            num_slots=10,
            item_shape=(4, 4, 3),
            item_dtype=np.uint8,
        )
        try:
            assert rb.num_slots == 10
            assert rb.item_shape == (4, 4, 3)
            assert rb.item_nbytes == 4 * 4 * 3 * 1  # uint8
            assert "test_props" in rb.name_prefix
        finally:
            rb.cleanup()

    def test_write_read_dados_corretos(self):
        """Verifica que dados escritos são lidos corretamente."""
        rb = SharedRingBuffer(
            name_prefix="test_wr",
            num_slots=5,
            item_shape=(8, 8, 3),
            item_dtype=np.uint8,
        )
        try:
            # Criar dado de teste com padrão reconhecível
            data = np.arange(8 * 8 * 3, dtype=np.uint8).reshape(8, 8, 3)

            slot_id = rb.acquire_slot()
            rb.write_slot(slot_id, data)
            result = rb.read_slot(slot_id)

            np.testing.assert_array_equal(result, data)
        finally:
            rb.cleanup()

    def test_read_slot_view_zero_copy(self):
        """Verifica que read_slot_view retorna uma view sem cópia."""
        rb = SharedRingBuffer(
            name_prefix="test_view",
            num_slots=3,
            item_shape=(4, 4, 3),
            item_dtype=np.uint8,
        )
        try:
            data = np.full((4, 4, 3), 42, dtype=np.uint8)

            slot_id = rb.acquire_slot()
            rb.write_slot(slot_id, data)
            view = rb.read_slot_view(slot_id)

            np.testing.assert_array_equal(view, data)
            # A view deve apontar para a memória compartilhada
            assert not view.flags.owndata
        finally:
            rb.cleanup()

    def test_multiplos_slots_independentes(self):
        """Verifica que cada slot armazena dados independentes."""
        rb = SharedRingBuffer(
            name_prefix="test_multi",
            num_slots=5,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            dados = []
            slot_ids = []
            for i in range(3):
                data = np.full((2, 2, 3), i * 10, dtype=np.uint8)
                sid = rb.acquire_slot()
                rb.write_slot(sid, data)
                dados.append(data)
                slot_ids.append(sid)

            # Verificar que cada slot tem o dado correto
            for sid, expected in zip(slot_ids, dados):
                result = rb.read_slot(sid)
                np.testing.assert_array_equal(result, expected)
        finally:
            rb.cleanup()

    def test_write_shape_incompativel_raises(self):
        """Verifica que escrita com shape errado gera ValueError."""
        rb = SharedRingBuffer(
            name_prefix="test_shape_err",
            num_slots=3,
            item_shape=(4, 4, 3),
            item_dtype=np.uint8,
        )
        try:
            wrong_shape = np.zeros((8, 8, 3), dtype=np.uint8)
            slot_id = rb.acquire_slot()
            with pytest.raises(ValueError, match="Shape incompatível"):
                rb.write_slot(slot_id, wrong_shape)
        finally:
            rb.cleanup()

    def test_write_dtype_incompativel_raises(self):
        """Verifica que escrita com dtype errado gera ValueError."""
        rb = SharedRingBuffer(
            name_prefix="test_dtype_err",
            num_slots=3,
            item_shape=(4, 4, 3),
            item_dtype=np.uint8,
        )
        try:
            wrong_dtype = np.zeros((4, 4, 3), dtype=np.float32)
            slot_id = rb.acquire_slot()
            with pytest.raises(ValueError, match="Dtype incompatível"):
                rb.write_slot(slot_id, wrong_dtype)
        finally:
            rb.cleanup()


class TestSharedRingBufferOcupacao:
    """Testes de métricas de ocupação."""

    def test_occupancy_vazio(self):
        """Buffer recém-criado deve ter ocupação 0."""
        rb = SharedRingBuffer(
            name_prefix="test_occ_empty",
            num_slots=10,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            assert rb.occupancy() == pytest.approx(0.0, abs=0.01)
            assert rb.slots_ocupados() == 0
        finally:
            rb.cleanup()

    def test_occupancy_parcial(self):
        """Ocupação deve refletir slots adquiridos."""
        rb = SharedRingBuffer(
            name_prefix="test_occ_partial",
            num_slots=10,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            # Adquirir 5 de 10 slots
            for _ in range(5):
                rb.acquire_slot()
            assert rb.occupancy() == pytest.approx(0.5, abs=0.01)
            assert rb.slots_ocupados() == 5
        finally:
            rb.cleanup()

    def test_occupancy_cheio(self):
        """Buffer cheio deve ter ocupação 1.0."""
        rb = SharedRingBuffer(
            name_prefix="test_occ_full",
            num_slots=5,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            for _ in range(5):
                rb.acquire_slot()
            assert rb.occupancy() == pytest.approx(1.0, abs=0.01)
            assert rb.slots_ocupados() == 5
        finally:
            rb.cleanup()

    def test_occupancy_apos_release(self):
        """Ocupação deve diminuir após release."""
        rb = SharedRingBuffer(
            name_prefix="test_occ_rel",
            num_slots=5,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            for _ in range(5):
                rb.acquire_slot()
            assert rb.slots_ocupados() == 5

            # Liberar 2 slots
            rb.release_slot()
            rb.release_slot()
            assert rb.slots_ocupados() == 3
            assert rb.occupancy() == pytest.approx(0.6, abs=0.01)
        finally:
            rb.cleanup()


class TestSharedRingBufferBackpressure:
    """Testes de backpressure (bloqueio quando cheio)."""

    def test_acquire_bloqueia_quando_cheio(self):
        """acquire_slot deve bloquear quando todos os slots estão ocupados."""
        rb = SharedRingBuffer(
            name_prefix="test_bp",
            num_slots=3,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            # Preencher todos os slots
            for _ in range(3):
                rb.acquire_slot()

            # Tentar adquirir com timeout curto — deve falhar
            with pytest.raises(TimeoutError):
                rb.acquire_slot(timeout=0.1)
        finally:
            rb.cleanup()

    def test_acquire_desbloqueia_apos_release(self):
        """acquire_slot deve desbloquear quando um slot é liberado."""
        rb = SharedRingBuffer(
            name_prefix="test_bp_rel",
            num_slots=2,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            # Preencher todos os slots
            rb.acquire_slot()
            rb.acquire_slot()

            # Liberar um slot
            rb.release_slot()

            # Agora deve conseguir adquirir
            slot_id = rb.acquire_slot(timeout=1.0)
            assert slot_id is not None
        finally:
            rb.cleanup()


def _worker_writer(
    name_prefix, num_slots, item_shape, item_dtype, sem_livres, slots_em_uso,
    slot_ids_out, num_items
):
    """Processo filho que escreve dados no Ring Buffer."""
    rb = SharedRingBuffer.connect(
        name_prefix=name_prefix,
        num_slots=num_slots,
        item_shape=item_shape,
        item_dtype=item_dtype,
        sem_livres=sem_livres,
        slots_em_uso=slots_em_uso,
    )
    try:
        for i in range(num_items):
            data = np.full(item_shape, i % 256, dtype=item_dtype)
            slot_id = rb.acquire_slot(timeout=5.0)
            rb.write_slot(slot_id, data)
            slot_ids_out.put((slot_id, i % 256))
    finally:
        rb.close()


def _worker_reader(
    name_prefix, num_slots, item_shape, item_dtype, sem_livres, slots_em_uso,
    slot_ids_in, results_out, num_items
):
    """Processo filho que lê dados do Ring Buffer e os verifica."""
    rb = SharedRingBuffer.connect(
        name_prefix=name_prefix,
        num_slots=num_slots,
        item_shape=item_shape,
        item_dtype=item_dtype,
        sem_livres=sem_livres,
        slots_em_uso=slots_em_uso,
    )
    try:
        for _ in range(num_items):
            slot_id, expected_value = slot_ids_in.get(timeout=5.0)
            data = rb.read_slot(slot_id)
            rb.release_slot()
            expected = np.full(item_shape, expected_value, dtype=item_dtype)
            results_out.put(np.array_equal(data, expected))
    finally:
        rb.close()


class TestSharedRingBufferMultiProcess:
    """Testes de leitura/escrita entre processos separados."""

    def test_writer_reader_entre_processos(self):
        """Verifica que dados escritos por um processo são lidos por outro."""
        item_shape = (16, 16, 3)
        item_dtype = np.uint8
        num_slots = 5
        num_items = 20

        rb = SharedRingBuffer(
            name_prefix="test_mp",
            num_slots=num_slots,
            item_shape=item_shape,
            item_dtype=item_dtype,
        )
        try:
            slot_ids_queue = mp.Queue()
            results_queue = mp.Queue()

            writer = mp.Process(
                target=_worker_writer,
                args=(
                    rb.name_prefix, num_slots, item_shape, item_dtype,
                    rb.sem_livres, rb.slots_em_uso,
                    slot_ids_queue, num_items,
                ),
            )
            reader = mp.Process(
                target=_worker_reader,
                args=(
                    rb.name_prefix, num_slots, item_shape, item_dtype,
                    rb.sem_livres, rb.slots_em_uso,
                    slot_ids_queue, results_queue, num_items,
                ),
            )

            writer.start()
            reader.start()

            writer.join(timeout=15)
            reader.join(timeout=15)

            assert not writer.is_alive(), "Writer não terminou"
            assert not reader.is_alive(), "Reader não terminou"

            # Verificar que todas as leituras foram corretas
            results = []
            while not results_queue.empty():
                results.append(results_queue.get_nowait())

            assert len(results) == num_items
            assert all(results), f"Algumas leituras falharam: {results}"
        finally:
            rb.cleanup()

    def test_backpressure_entre_processos(self):
        """Verifica que o produtor bloqueia quando o buffer enche."""
        item_shape = (4, 4, 3)
        item_dtype = np.uint8
        num_slots = 3
        # Enviar mais itens que slots — o writer deve bloquear
        num_items = 10

        rb = SharedRingBuffer(
            name_prefix="test_mp_bp",
            num_slots=num_slots,
            item_shape=item_shape,
            item_dtype=item_dtype,
        )
        try:
            slot_ids_queue = mp.Queue()
            results_queue = mp.Queue()

            writer = mp.Process(
                target=_worker_writer,
                args=(
                    rb.name_prefix, num_slots, item_shape, item_dtype,
                    rb.sem_livres, rb.slots_em_uso,
                    slot_ids_queue, num_items,
                ),
            )
            reader = mp.Process(
                target=_worker_reader,
                args=(
                    rb.name_prefix, num_slots, item_shape, item_dtype,
                    rb.sem_livres, rb.slots_em_uso,
                    slot_ids_queue, results_queue, num_items,
                ),
            )

            writer.start()
            # Dar tempo para o writer encher o buffer e bloquear
            time.sleep(0.2)
            reader.start()

            writer.join(timeout=15)
            reader.join(timeout=15)

            assert not writer.is_alive()
            assert not reader.is_alive()

            results = []
            while not results_queue.empty():
                results.append(results_queue.get_nowait())

            assert len(results) == num_items
            assert all(results)
        finally:
            rb.cleanup()


class TestSharedRingBufferCleanup:
    """Testes de limpeza e liberação de recursos."""

    def test_cleanup_nao_levanta_excecao(self):
        """cleanup() não deve levantar exceção mesmo se chamado várias vezes."""
        rb = SharedRingBuffer(
            name_prefix="test_clean",
            num_slots=3,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        rb.cleanup()
        # Chamar novamente não deve dar erro
        rb.cleanup()

    def test_close_processo_filho(self):
        """close() em processo filho não deve desalocar a memória."""
        rb = SharedRingBuffer(
            name_prefix="test_close_child",
            num_slots=3,
            item_shape=(2, 2, 3),
            item_dtype=np.uint8,
        )
        try:
            # Simular conexão de processo filho
            child_rb = SharedRingBuffer.connect(
                name_prefix=rb.name_prefix,
                num_slots=rb.num_slots,
                item_shape=rb.item_shape,
                item_dtype=rb._item_dtype,
                sem_livres=rb.sem_livres,
                slots_em_uso=rb.slots_em_uso,
            )
            child_rb.close()

            # O buffer original deve continuar funcionando
            slot_id = rb.acquire_slot()
            data = np.ones((2, 2, 3), dtype=np.uint8)
            rb.write_slot(slot_id, data)
            result = rb.read_slot(slot_id)
            np.testing.assert_array_equal(result, data)
        finally:
            rb.cleanup()

    def test_repr(self):
        """__repr__ deve retornar string informativa."""
        rb = SharedRingBuffer(
            name_prefix="test_repr",
            num_slots=10,
            item_shape=(4, 4, 3),
            item_dtype=np.uint8,
        )
        try:
            rep = repr(rb)
            assert "test_repr" in rep
            assert "10" in rep
            assert "(4, 4, 3)" in rep
        finally:
            rb.cleanup()
