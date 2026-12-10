# -*- coding: utf-8 -*-
"""
Точка входа в игру «НЕБЕСНЫЙ ШТУРМ».

Вся улучшенная игра находится в jet.py. Этот файл оставлен для удобства:
можно запускать как main.py, так и jet.py — откроется одна и та же игра.

Старые версии сохранены рядом:
  main_old_backup.py — прежний main.py
  jet_old_backup.py  — прежний jet.py
"""

import asyncio
import jet


if __name__ == "__main__":
    asyncio.run(jet.main())
