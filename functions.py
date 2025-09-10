import requests

def check_level(value):
    if value >= 8.9:
        return '❗️ Экстремальная буря, G5'
    if value >= 7.9:
        return '❗️ Очень сильная буря, G4'
    if value >= 6.5:
        return '❗️ Сильная буря, G3'
    if value >= 7.9:
        return '🟡 Средняя буря, G2'
    if value >= 5:
        return '🟡 Слабая буря, G1'
    if value >= 4:
        return '🔅 Возможны геомагнитные возмущения!'
    if value < 4:
        return '😌 Сегодня всё должно быть спокойно'



def get_info():
    url = 'https://xras.ru/txt/kpf_RBM3.txt'
    try:
        response = requests.get(url)
    except:
        return 'Произошла ошибка на нашей стороне. Извините!'
    A = response.text.split('\n')
    #print(A)
    today = A[-2].split('| ')
    tomorrow = A[-3].split('| ')
    today_date = today[0].split('-')[::-1]
    tomorrow_date = tomorrow[0].split('-')[::-1]
    today_max = today[3]
    tomorrow_max = tomorrow[3]
    tod_ind = today.index(today_max, 4)
    tom_ind = today.index(today_max, 4)
    #print(tod_ind, tom_ind)
    result = f"""Прогноз на сегодня ({'.'.join(today_date)}):
Максимальное значение: {today_max} 
{check_level(float(today_max))}

Прогноз на завтра ({'.'.join(tomorrow_date)}):
Максимальное значение: {tomorrow_max}   
{check_level(float(tomorrow_max))}"""
    return result