# -*- coding: utf-8 -*-        # для отображения символов в корректной кодировке при исполнении черех CRON
#!/usr/bin/python2.7

import sys

import requests
import logging
from logging.handlers import RotatingFileHandler

# ДОПОЛНИТЕЛЬНО для отключения оповещения об отключении проверки SSL-сертификата
import warnings
# Отключаем предупреждение о непроверенном SSL
warnings.filterwarnings('ignore', category=requests.packages.urllib3.exceptions.InsecureRequestWarning)

# дополнительное определение кодировки для Pythin 2
reload(sys)
sys.setdefaultencoding('utf8')



"""
  Описание скрипта
  -----------------

Скрипт написан для поискав в Наумен пользователей по определенным параметрам, и для внесения изменений в аккаунты данных пользователей.
    Результаты (предварительтные и конечные)  выводятся на экран и в логфайл
        
        Аккуратнее: Логфайл при каждом запуске скрипта перезаписывается!
        
"""





"""  настойки систем
_____________________________________________________________________________________________________________________________________________________"""

  #------------------
  #  NaumenCC Settings
  # ------------------
username = "local.scripts"
api_token = "APItokenNaumen"
headers = {"Content-Type": "application/json",
            "Username": username,
            "X-API-Key": api_token}
max_retries = 3


    # ------------------
    # set loggimg
    # ------------------

log_file = './Naumen_seasrchUsersDataAndChange_Python2.7.log'
logger = logging.getLogger(log_file)
logger.setLevel(logging.DEBUG)
handler = RotatingFileHandler(log_file, mode='w')
formatter = logging.Formatter()
handler.setFormatter(formatter)
logger.addHandler(handler)


    # ------------------
    #  общие настройки
    # ------------------

for_employee_change_data_list = []          # список учеток в которые требуется внести изменения



"""  КОНЕЦ 
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""









# получение списка сотрудников, прописанных в Naumen (и уволенным (removed) в том числе)
    # при with_removed = True выводит list уволенных сотрудников
    # при with_removed = Fale выводит list не уволенных сотрудников
def read_emmpmloyees_list(with_removed):
    if with_removed: with_removed = "?removed=true"
    else: with_removed = ""
    try:
        link = "https://sd-ncc01.sd.local/api/v2/employees/" + with_removed
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()
    except Exception as e:
        print 'Error with api-request read_employees_list ' + str(e)
    finally:
        if response:
            response.close()


# изменение или удаление сотрудника
def chage_or_remove_employee(login, json_data, counter):
    if (counter > max_retries): return login + " : Too much attempts with API-connection"
    link = "https://sd-ncc01.sd.local/api/v2/employees/" + login
    try:
        response = requests.put(link, json=json_data, headers=headers, timeout=(1, 3), verify=False)
        if (response.status_code != 200):
            return (login + ' : получен status_code ' + str(response.status_code))
        else:
            return login + ' : ' + u'\u2713'
    except Exception as e:
        counter += 1
        return chage_or_remove_employee(login, json_data, counter)
    finally:
        if response:
            response.close()




    #-------------------------------------------------------------------------------------------------
    # сама прога
    #------------

# получение списка сотрудников, прописанных в Naumen (и уволенных (removed) в том числе)
employees_removed_list = read_emmpmloyees_list(with_removed = True)                 # список уволенных сотрудников
employees_not_removed_list = read_emmpmloyees_list(with_removed = False)            # список не уволенных сотрудников
employees_list = employees_removed_list['items'] + employees_not_removed_list['items']  # полный список сотрудников

print "уволенных сотрудников ", len(employees_removed_list['items'])
logger.info( "уволенных сотрудников " + str(len(employees_removed_list['items'])))
print "не уволенных сотрудников ", len(employees_not_removed_list['items'])
logger.info( "не уволенных сотрудников " + str(len(employees_not_removed_list['items'])))
print "всего сотрудников ", len(employees_list)
logger.info( "всего сотрудников " + str(len(employees_list)))

# рассматривается каждый сотрудник из полученного списка и его параметры (какие нужны)
print "\nТекущие настройки:"
logger.info ("\nТекущие настройки:")
for employee_data in employees_list:
        # открытие данных по учетке
    employee = employee_data['login']

        # проверка не является ли эта учетка уже удаленной (removed)
    if employee_data['removed']: login_removed = "login removed " + employee_data['removalDate']  # прописывается метка, что учетка уволилась :-)
    else: login_removed = ""

        # проверка не прописан ли на учетке Zoiper (в поле comment = email 9xxxxxxxxx )
    if employee_data['comment'].find("email") != -1 and len(employee_data['comment'].split(" ")[1]) == 10 and employee_data['comment'].split(" ")[1].isdigit():
    # if employee_data['comment'].find("email") != -1 :
        login_Zoiper = "It is a comment for Zoiper: " + employee_data['comment']  # сохраняется сам коммент с меткой
            # и пополняется список учеток в которые требуется внести изменения
        for_employee_change_data_list.append(employee)
    else: login_Zoiper = ""

    # login_Zoiper = employee_data['comment']  # сохраняется сам коммент

         # вывод полученной инфо по всем пользователям ситемы на экран и в логфайл
    print "\t", employee, (18+(25-len(employee)))*" ", login_removed, login_Zoiper
    logger.info ("\t" + employee + "\t" + login_removed + "\t" + login_Zoiper)



print "\n---------------------------------------------------------\nВносим изменения:\n\tКомментарий 'email .........' удаляется из " + str(len(for_employee_change_data_list)) + " учеток"
logger.info ("\n---------------------------------------------------------\tВносим изменения:\n\t\tКомментарий 'email .........' удаляется из " + str(len(for_employee_change_data_list)) + " учеток")

# # внесение изменений в собранные учетки
# for employee_change in for_employee_change_data_list:
#         # удалить комментария (о подключении Zoiper)
#     json_data = {"comment": ""}       # удаление содержимого поля comment
#         # операция удаления
#     response = chage_or_remove_employee(employee_change, json_data, 1)  # внесение изменений в login_destination по ролям и профилу
#     print response
#     logger.info ("\t" + response)

exit(0)




