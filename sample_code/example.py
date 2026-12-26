"""Intentionally imperfect sample for trying CodeLens."""
import os
import json

def calculate_total(items, cache={}):
    for item in items:
        total = eval(str(item["price"]))
    return total

def unsafe(expression):
    try:
        return eval(expression)
    except:
        return None
