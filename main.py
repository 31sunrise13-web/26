# Шаг 1. Соберите клиента с двумя режимами
import os
import json
import requests

REAL = os.getenv('REAL_LLM') == '1'
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')

def ask(messages, temperature=0.2, url='http://127.0.0'):
    payload = {
        'model': MODEL,
        'messages': messages,
        'stream': False,
        'options': {'temperature': temperature, 'top_p': 0.9}
    }
    if not REAL:
        return {
            'message': {'content': '[ИМИТАЦИЯ] ' + messages[-1]['content']},
            'mode': 'mock'
        }
    response = requests.post(url, json=payload, timeout=90)
    response.raise_for_status()
    return response.json()

# Шаг 2 и Задание 1. Сохраните историю из трёх вопросов
print('--- Задание 1: История из трёх вопросов ---')
history = [{'role': 'system', 'content': 'Отвечай кратко.'}]
questions = [
    'Как сохранить игру?',
    'А как загрузить её?',
    'Как сделать резервную копию?'
]
for question in questions:
    history.append({'role': 'user', 'content': question})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role': 'assistant', 'content': answer})
    except (requests.RequestException, KeyError, ValueError) as e:
        history.pop()
        print('Ошибка API:', type(e).__name__)
        break

with open('dialog.json', 'w', encoding='utf-8') as f:
    json.dump({'mode': 'real' if REAL else 'mock', 'messages': history}, f, ensure_ascii=False, indent=2)

print('Сообщений:', len(history))
roles_count = {}
for m in history:
    roles_count[m['role']] = roles_count.get(m['role'], 0) + 1
print('Роли в dialog.json:', roles_count)

# Шаг 3 и Задание 3. Проверьте параметры и формат
print('\n--- Шаг 3 и Задание 3: Проверка параметров temperature ---')
question_param = [{'role': 'user', 'content': 'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question_param, temp)
        print('temperature', temp, data['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('Нет корректного ответа сервера')
        break

# Задание 2. Проверка обработки сбоя (имитация обращения к закрытому порту 1)
print('\n--- Задание 2: Проверка обработки сбоя на порту 1 ---')
old_real = REAL
REAL = True
fail_history = [{'role': 'system', 'content': 'Отвечай кратко.'}, {'role': 'user', 'content': 'Тест сбоя'}]
try:
    ask(fail_history, url='http://127.0.0')
except (requests.RequestException, KeyError, ValueError) as e:
    fail_history.pop()
    print('Ошибка API перехвачена без traceback:', type(e).__name__)
    with open('dialog_error_test.json', 'w', encoding='utf-8') as f:
        json.dump({'mode': 'real_error_test', 'messages': fail_history}, f, ensure_ascii=False, indent=2)
    print('Сообщений после отката (pop):', len(fail_history))
finally:
    REAL = old_real

# Мини-челлендж: Пограничный случай (передача истории без реплики пользователя / только system)
print('\n--- Мини-челлендж: Диалог только с системным сообщением ---')
only_sys = [{'role': 'system', 'content': 'Ты игровой помощник.'}]
res_sys = ask(only_sys)
print('Ответ модели на пустой диалог (только system):', res_sys['message']['content'])
