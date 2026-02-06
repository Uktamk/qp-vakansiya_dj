import string
import random

def generate_random_username(length=12):
    # Символы, используемые для генерации username
    characters = string.ascii_lowercase + string.digits

    # Генерация случайного username
    username = ''.join(random.choice(characters) for _ in range(length))

    return username