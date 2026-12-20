#!/usr/bin/python2
# -*- coding: utf-8 -*-
import sys

import requests
import os
import time
import re
import json
import psycopg2.extras


"""
    скрипт читает из Наумер данные определенного User, и распечатывает указанные
        Имя User по которому вывести данные задаётся в переменной employee
"""

employee = "WhiteGray"



# дополнительное определение кодировки для Pythin 2
reload(sys)
sys.setdefaultencoding('utf8')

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
    #  DB Settings
    # ------------------
db_host = "hostNameDB"
db_port = "5432"
db_name = "reportdb"
db_user = "nau_read_only"
db_pass = "password"
db_scheme = "public"
db_connect_timeout = "2"
db_options = '-c search_path=' + db_scheme
conn_string = "host='%s' port='%s' dbname='%s' user='%s' password='%s' connect_timeout='%s' options='%s'" % (db_host, db_port, db_name, db_user, db_pass, db_connect_timeout, db_options)

    # ------------------
    #  общие настройки
    # ------------------
clear = lambda: os.system('clear') or None




# чтение свойств сотрудника
def read_employee_conf(employee):
    try:
        link = "http://10.20.10.235:8080/api/v2/employees/" + employee
        response = requests.get(link, headers=headers, timeout=(1, 3))
        data = response.json()
        if str(data).find("'status': 404") != -1:
            return "такого логина нет"
        else:
            return data
    except Exception as e:
        print 'Error with api-request read_employee_conf ' + str(e)
    finally:
        if response:
            response.close()






# получение списка ролей сотрудника (возвращает list)
def get_employees_roles(login):
    try:
        link = "http://10.20.10.235:8080/api/v2/employees/" + login + "/role"
        response = requests.get(link, headers=headers, timeout=(1, 3))
        return response.json()
    except Exception as e:
        return 'Error with api-reques get_employees_roles: ' + str(e)
    finally:
        if response:
            response.close()


def printVariableWithCheckIt(nameVariablr, response, variable):
  try:
    # print "nameVariablr = ", nameVariablr
    # print "variable = ", variable

    tryVar = response[variable].encode('cp866')
    print "\t\t", nameVariablr, "\t", tryVar

  except Exception as e:
    print '\t\t\tзапрошено', nameVariablr, ', но параметр ', variable, ' в данный момент почему-то не приходит  по REST (хотя в других случаях он есть!)'
    print "\t\t\t",e





if __name__ == "__main__":
    employee_data = read_employee_conf(employee)
    print employee_data
    print "\n\n\t   Данные из НауменКЦ:"
    printVariableWithCheckIt("login", employee_data, "login")
    printVariableWithCheckIt("title", employee_data, "title")
    printVariableWithCheckIt("email", employee_data, "email")
    printVariableWithCheckIt("Внутренний телефон", employee_data, "internalPhoneNumber")
    printVariableWithCheckIt("Домашний телефон", employee_data, "homePhoneNumber")
    printVariableWithCheckIt("Рабочий телефон", employee_data, "workPhoneNumber")
    printVariableWithCheckIt("Комментарий", employee_data, "comment")
    if employee_data['removed']: print accountDismiss, "\n\t\t\tв Наумен даннай УЗ уже уволена!\n"
    exit(0)
