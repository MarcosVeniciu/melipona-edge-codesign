"""Modulo src"""
import sys
from . import tuning_model
sys.modules.setdefault("src.tuning", tuning_model)
