from xmlrpc.client import Fault

import requests

SL = {'4': '🕛 00:00', '5': '🕒 03:00', '6': '🕕 06:00', '7': '🕘 09:00', '8': '🕛 12:00', '9': '🕒 15:00', '10': '🕕 18:00',
      '11': '🕘 21:00'}


def check_level(value, prim=False, yest=False):
    # значение - укороченное ли - вчерашний ли день
    if value >= 8.9:
        if prim:
            return '❗️ G5'
        return '❗️ Экстремальная буря, G5'
    if value >= 7.9:
        if prim:
            return '❗️ G4'
        return '❗️ Очень сильная буря, G4'
    if value >= 6.5:
        if prim:
            return '❗️ G3'
        return '❗️ Сильная буря, G3'
    if value >= 7.9:
        if prim:
            return '🟡 G2'
        return '🟡 Средняя буря, G2'
    if value >= 5:
        if prim:
            return '🟡 G1'
        return '🟡 Слабая буря, G1'
    if value >= 4:
        if yest:
            return '🔅 Были геомагнитные возмущения!'
        if prim:
            return '🔅'
        return '🔅 Возможны геомагнитные возмущения!'
    if value < 4:
        if yest:
            return '😌 Всё было спокойно'
        if prim:
            return '😌'
        return '😌 Всё должно быть спокойно'


def yest_frcst():
    url = 'https://xras.ru/txt/kp_RAL5.txt'
    try:
        response = requests.get(url)
    except:
        return 'Произошла ошибка на нашей стороне. Извините!'
    A = response.text.split('\n')
    today = A[-2].split('| ')
    tomorrow = A[-3].split('| ')
    today_date = today[0].split('-')[::-1]
    tomorrow_date = tomorrow[0].split('-')[::-1]
    today_max = today[4]
    tomorrow_max = tomorrow[4]
    tod_ind = str(today.index(today_max, 5, 13) - 1)
    tom_ind = str(tomorrow.index(tomorrow_max, 5, 13) - 1)
    result = f"""<b>{'.'.join(today_date)}:</b>
Максимальное значение: {today_max} {SL[tod_ind]}
{check_level(float(today_max), False, True)}

<b>{'.'.join(tomorrow_date)}:</b>
Максимальное значение: {tomorrow_max} {SL[tom_ind]}   
{check_level(float(tomorrow_max), False, True)}"""
    return result


def tod_frcst():
    url = 'https://xras.ru/txt/kpf_RBM3.txt'
    sec_url = 'https://xras.ru/txt/kp_RAL5.txt'
    flag = True
    try:
        response = requests.get(url)
    except:
        return 'Произошла ошибка на нашей стороне. Извините!'
    try:
        sec_response = requests.get(sec_url)
    except:
        flag = False
    A = response.text.split('\n')
    today = A[-2].split('| ')
    today_date = today[0].split('-')[::-1]
    today_max = today[3]
    tod_ind = str(today.index(today_max, 4, 12))
    sec_today_max = -1
    if flag:
        B = sec_response.text.split('\n')
        sec_today = B[-4].split('| ')
        sec_today_max = sec_today[4]
        try:
            sec_tod_ind = str(sec_today.index(sec_today_max, 5, 13) - 1)
        except:
            sec_today_max = -1
    if float(sec_today_max) > float(today_max):
        today_max = sec_today_max
        tod_ind = sec_tod_ind
    result = f"""<b>Прогноз на сегодня ({'.'.join(today_date)}):</b>
Максимальное значение: {today_max} - {SL[tod_ind]}
{check_level(float(today_max))}\n\n"""
    for i in range(4, 12):
        if sec_today[i + 1] != 'null':
            if float(sec_today[i + 1]) < 0:
                today[i] = str(float(sec_today[i + 1]) * -1)
            else:
                today[i] = sec_today[i + 1]
        result += f'{SL[str(i)]} - {float(today[i])} - {check_level(float(today[i]), True)}\n'
    return result


def tod_tom_frcst():
    url = 'https://xras.ru/txt/kpf_RBM3.txt'
    sec_url = 'https://xras.ru/txt/kp_RAL5.txt'
    flag = True
    try:
        response = requests.get(url)
    except:
        return 'Произошла ошибка на нашей стороне. Извините!'
    try:
        sec_response = requests.get(sec_url)
    except:
        flag = False
    A = response.text.split('\n')
    today = A[-2].split('| ')
    tomorrow = A[-3].split('| ')
    today_date = today[0].split('-')[::-1]
    tomorrow_date = tomorrow[0].split('-')[::-1]
    today_max = today[3]
    tomorrow_max = tomorrow[3]
    tod_ind = str(today.index(today_max, 4, 12))
    tom_ind = str(today.index(today_max, 4, 12))
    sec_today_max = -1
    if flag:
        B = sec_response.text.split('\n')
        sec_today = B[-4].split('| ')
        sec_today_max = sec_today[4]
        try:
            sec_tod_ind = str(sec_today.index(sec_today_max, 5, 13) - 1)
        except:
            sec_today_max = -1
    if float(sec_today_max) > float(today_max):
        today_max = sec_today_max
        tod_ind = sec_tod_ind
    result = f"""<b>Прогноз на сегодня ({'.'.join(today_date)}):</b>
Максимальное значение: {today_max} {SL[tod_ind]}
{check_level(float(today_max))}
Смотреть прогноз по часам: /today

<b>Прогноз на завтра ({'.'.join(tomorrow_date)}):</b>
Максимальное значение: {tomorrow_max} {SL[tom_ind]}   
{check_level(float(tomorrow_max))}"""
    return result
