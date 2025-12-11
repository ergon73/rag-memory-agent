#!/usr/bin/env python3
"""
Конфигурация логирования для RAG-агента
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(name: str, log_dir: str = "logs") -> logging.Logger:
    """
    Настраивает логгер с сохранением в файл и выводом в консоль.
    
    Args:
        name: Имя логгера (обычно __name__)
        log_dir: Директория для сохранения логов
    
    Returns:
        Настроенный логгер
    """
    # Создаем директорию для логов
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)
    
    # Создаем логгер
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Удаляем существующие обработчики, чтобы не дублировать логи
    logger.handlers.clear()
    
    # Формат логов
    log_format = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Обработчик для файла (все логи)
    log_filename = log_path / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_filename, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_format)
    
    # Обработчик для консоли (только INFO и выше)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_format = logging.Formatter('%(levelname)s - %(message)s')
    console_handler.setFormatter(console_format)
    
    # Добавляем обработчики
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_operation(logger: logging.Logger, operation: str, **kwargs):
    """
    Логирует операцию с дополнительными параметрами.
    
    Args:
        logger: Логгер
        operation: Название операции
        **kwargs: Дополнительные параметры для логирования
    """
    details = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
    logger.info(f"{operation} | {details}")


def log_error(logger: logging.Logger, operation: str, error: Exception, **kwargs):
    """
    Логирует ошибку с деталями.
    
    Args:
        logger: Логгер
        operation: Название операции
        error: Исключение
        **kwargs: Дополнительные параметры
    """
    details = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
    logger.error(f"{operation} FAILED | {details} | Error: {str(error)}", exc_info=True)


def log_performance(logger: logging.Logger, operation: str, duration: float, **kwargs):
    """
    Логирует производительность операции.
    
    Args:
        logger: Логгер
        operation: Название операции
        duration: Время выполнения в секундах
        **kwargs: Дополнительные метрики
    """
    metrics = ", ".join([f"{k}={v}" for k, v in kwargs.items()])
    logger.info(f"{operation} PERFORMANCE | duration={duration:.2f}s, {metrics}")

