#!/opt/naumen/nauphone/bin/python2
# -*- coding: utf-8 -*-

import sys
import requests
import os
import time
import re
import json
import psycopg2.extras
import ldap3
from ldap3 import Server, Connection, ALL, SUBTREE, SAFE_SYNC
from ldap3.utils.conv import escape_filter_chars
from datetime import datetime, timedelta

# ДОПОЛНИТЕЛЬНО для отключения оповещения об отключении проверки SSL-сертификата
import warnings
# Отключаем предупреждение о непроверенном SSL
warnings.filterwarnings('ignore', category=requests.packages.urllib3.exceptions.InsecureRequestWarning)

# дополнительное определение кодировки для Pythin 2
reload(sys)
sys.setdefaultencoding('utf8')

# основное-первое меню
def main():
    clear()
    print '--- Добро пожаловать в скрипт по автоматизации рутинных задач Naumen!'
    print '--- \t(для более полного отображения информации, надо запустить скрипт с аргументом "-moreInfo")'
    print '--- Пожалуйста, выберите по какой области NCC будут изменения / требуется инфо (введите цифру):'
    print '--- 1) Супервизоры и «Другие участники»'
    print '--- 2) Операторы'
    print '--- 3) Сотрудники (разные роли)'
    print '--- 4) Проекты'
    print '--- 5) Отделы'
    print '--- 9) Операции\n'
    line = enter_digit(1,9)
    if line == '1': for_supervisors()
    elif line == '2': for_operators()
    elif line == '3': for_employee()
    elif line == '4': for_projects()
    elif line == '5': for_departments()
    elif line == '6': main()
    elif line == '7': main()
    elif line == '8': main()
    elif line == '9': operations()
    return


# меню 1) Супервизоры и «Другие участники»'
def for_supervisors():
    clear()
    print '--- изменение для Супервизорпов и «Другие участники» Naumen!'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Добавление «Другие участники» на проекты'
    print '--- 2) Удаление «Другие участники» на проектах'
    print '--- 3) Добавление Супервизоров на отделы'
    print '--- 4) Инфо в каких отделах Пользователь назначен Супервизором'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,4)
    if line == '1': add_supervisors()
    elif line == '2': change_supervisors_remove()
    elif line == '3': add_supervisors_to_departments()
    elif line == '4':
        clear()
        print "\t\tИнфо в каких отделах Пользователь назначен  Супервизором\n"
        action_message = '--- Введите логин и нажмите клавишу Enter. Пример: s.belyakov\n'
        login = add_employee (action_message)
        which_departaments_have_user_as_supervisor (login)
    elif line == '0': main()
    return


# меню 1)-1) Добавление «Другие участники» на проекты
def add_supervisors():
    clear()
    print '--- Добавление «Другие участники» на проекты'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print ('--- 1) копирование «Другие участники» из другого проекта-источника\n'
       '\t\t\t«Другие участники» из определенного проекта добавятся в указанные проекты\n'
       '\t\t\tИмеющиеся на данный момент «Другие участники» в указанных проектах будут сохранены')
    print ('--- 2) ручное добавление «Другие участники»\n'
           '\t\t\tЗдесь можно определить группу, и прописать ее в несколько проектов в поле «Другие участники»\n'
           '\t\t\tУчастникам группы проекты добавляются. Те, что уже были прописаны, не удаляются')
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0, 2)
    if line == '1': list_supervisors = add_supervisors_1_list_sv()
    elif line == '2':
        action_message = '--- Ручное добавление «Другие участники»'
        list_supervisors = add_supervisors_2_list_sv(action_message)
    elif line == '0': main()
    clear()
    action_message = '--- Введите по одному corebo-идентификатору проекта в каждой новой строке. В данные проекты будут добавлены супервизоры из прошлого шага. Отправка пустой строки сигнализирует об окончании ввода. Пример строки - corebo00000000000obnlna90keonebs\n'
    list_projects = enter_projects_id(action_message)
    list_answers = []
    for pr in list_projects:
        max_count = len(list_supervisors)
        current_count = 1
        for sv in list_supervisors:
            clear()
            print('--- Работа с проектом ' + pr + '\n')
            print '--- Progress ' + str(current_count) + '/' + str(max_count)# + ,
            line = sv.rstrip().split(':')
            result = add_supervisors_request(str(line[1]), str(line[0]), pr, 1)
            if result != '': list_answers.append(result)
            current_count += 1
#            time.sleep(1)
        if (len(list_answers) > 0):
            print ('\n\n--- Результаты:')
            for answer in list_answers:
                print "\t--- ", answer
    print('\n--- Супервизоры успешно добавлены! Программа закрывается.')
    return


# меню 1)-2) Удаление «Другие участники» на проектах
def change_supervisors_remove():
    clear()
    print '--- Удаление «Другие участники» на проектах'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print ('--- 1) Выборочное удаление «Другие участники» на проектах\n'
           '\t\t(т.е. определенные учетки Пользователей с определенными ролями удаляются из списка «Другие участники» определенных Проектов)')
    print ('--- 2) Удаление всех «Другие участники» на проектах')
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,2)
    if line == '1': remove_some_other_participants_from_project()
    elif line == '2': remove_all_other_participants_from_project()
    elif line == '0': main()
    return


# меню 1)-3) Добавление Супервизоров на отделы
def add_supervisors_to_departments():
    clear()
    print '--- Добавление Супервизоров в отделы'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) копирование доступов в отделы по аналогии с другим Супервизором'
    print '--- 2) ручное добавление Супервизоров в отделы\n'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0, 2)
    if line == '1': list_departments = add_supervisors_to_departments_1_list_dep()
    elif line == '2': list_departments = add_supervisors_to_departments_2_list_dep()
    elif line == '0': main()
    clear()
    print ('\tВведите логины супервизоров, которых необходимо добавить на выбранные ранее отделы.\n'
           'Вводим по одному логину в каждой новой строке.\n'
           'Отправка пустой строки сигнализирует об окончании ввода. Пример - d.stetskiy\n')
    list_supervisors = add_employees_2_list_op()   # запрос ввода списка супервизоров
    list_errors = []
    max_count = len(list_departments)
    current_count = 1
    for dep in list_departments:
        clear()
        link = "https://nostname_сервер_NCC/api/v2/ous/" + dep + "/supervisors"
        print '--- Progress ' + str(current_count) + '/' + str(max_count) + '\n'
        print('--- Работа с отделом ' + dep + '\n')
        result = add_supervisors_to_departments_request(list_supervisors, link ,1)
        current_count += 1
        if result != '':
            print('--- Возникла ошибка при добавлении супервизоров.\n\t' + result + '\tНужно проверить их роли и запустить скрипт заново')
            return
    print('\n--- Супервизоры успешно добавлены! Программа закрывается.')
    return


# меню 2) Операторы
def for_operators():
    clear()
    print '--- изменение для Операторов Naumen!'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Добавление операторов на проекты'
    print '--- 2) Удаление всех проектов у операторов (но только тех, где они участвуют в роли Оператор)'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,2)
    if line == '1': add_operators()
    elif line == '2': delete_projects_from_operator()
    elif line == '0': main()
    return


# меню 2)-1) Добавление операторов на проекты
def add_operators():
    clear()
    print '--- Добавление операторов на проекты'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) копирование операторов из проекта-источника на другие проекты'
    print ('--- 2) ручное добавление операторов\n'
            '\t\t\tЗдесь можно определить группу, и прописать ее Операторами в несколько проектов\n'
            '\t\t\tУчастникам группы проекты добавляются. Те, что уже были прописаны, не удаляются\n')
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0, 2)
    clear()
    if line == '1': list_operators = add_operators_1_list_op()
    elif line == '2':
        print "\t\tРучное добавление операторов\n"
        list_operators = add_employees_2_list_op()
    elif line == '0': main()
    clear()
    action_message = '--- Введите по одному corebo-идентификатору проекта в каждой новой строке. В данные проекты будут добавлены операторы из прошлого шага. Отправка пустой строки сигнализирует об окончании ввода. Пример строки - corebo00000000000obnlna90keonebs\n'
    list_projects = enter_projects_id(action_message)
    list_answers = []

    for pr in list_projects:
        print('--- Работа с проектом ' + pr + '\n')
        max_count = len(list_operators)
        current_count = 1
        for op in list_operators:
            clear()
            print '--- Progress ' + str(current_count) + '/' + str(max_count)# + ,
            result = add_operators_request(str(op), pr, 1)
            if result != '': list_answers.append(result)
            current_count += 1
#            time.sleep(1)
    if (len(list_answers) > 0):
        print ('\n\n--- Результаты:')
        for answer in list_answers:
            print('--- ' + str(answer))
    print('\n--- Операторы успешно добавлены! Программа закрывается.')
    return


# меню 3) Сотрудники (разные роли)
def for_employee():
    clear()
    print '--- Изменения для Сотрудников (разные роли)'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print ('--- 1) Копирование свойств сотрудника на группу сотрудников с заменой проектов\n'
           '\t\t\tсинхронизируются роли, участие в проектах (имеющиеся проекты удаляются)\n'
           '\t\t\tИ если сотрудники работают в одном отделе, то синхронизируется и профиль')
    print ('--- 2) Копирование свойств сотрудника на группу сотрудников с добавлением проектов\n'
           '\t\t\tсинхронизируются роли, добавляется участие в проектах\n'
           '\t\t\t   (новые проекты + сохраняются имеющиеся при условии, что осталась требуемая Роль).\n'
           '\t\t\tИ если сотрудники работают в одном отделе, то синхронизируется и профиль')
    print '--- 3) Сравнение настроек группы сотрудников с образцом'
    print '--- 6) Инфо по сотрудникам'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,9)
    if line == '1':  synchronization_employees_projects(copy_with_save_aviable_projects = False)
    elif line == '2':  synchronization_employees_projects(copy_with_save_aviable_projects = True)
    elif line == '3':  check_employee_data()
    elif line == '6': info_employee()
    elif line == '7': for_employee()
    elif line == '8': for_employee()
    elif line == '9': for_employee()
    elif line == '0': main()
    return


# меню 3)-6) Инфо по сотрудникам
def info_employee():
    clear()
    print '--- Разная инфо по сотрудникам'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Инфо в каких проектах прописан сотрудник (по УЗ)'
    print '--- 2) Поиск инфо списка сотрудников в AD по ФИО'
    print '--- 3) Поиск инфо списка сотрудников в AD по УЗ'
    print '--- 4) Инфо прописан ли у сотрудника (из списка) e-mail (по данным из AD по УЗ)'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,9)
    if line == '1':
        action_message = '--- Введите логин и нажмите клавишу Enter. Пример: s.belyakov\n'
        login = add_employee(action_message)  # запрос логина
        login_data = read_employee_conf(login)  # получение данных по логину
        role_in_project_review = from_DB_user_active_roles_and_projects(login_data['uuid'])  # получение списка Проектов и Ролей
        print "Пользователю {name} ({login}) назначены проекты:".format(name = str(login_data['title']), login = login)
        print "\t\tПроект\t\t\t\t\t\t\tID проекта\t\t\t\tРоль"
        for users_project_data in role_in_project_review:
            role = users_project_data[3]
            if users_project_data[2] == "participaints": role = "Оператор"
            spaces = (7+(50-len(str(users_project_data[1]).decode())))*" "        # для выравнивания положения значений в выводимой таблице
            print ("\t{project}" + spaces + "{uuid}\t{role}").format(project = users_project_data[1], uuid = users_project_data[0], role = role)
    elif line == '2': searchUsers_byName_in_AD()
    elif line == '3': searchUsers_byAccount_in_AD()
    elif line == '4':
        action_message = '--- Введите по одному логину в каждой новой строке.\n\tОтправка пустой строки сигнализирует об окончании ввода.\n\tПример строки - its.primer\n'
        user_list = enter_data_list(action_message, True)     # ввод списка логинов сотрудников без проверки, что они есть в системе,
        check_mailboxes(user_list)
    elif line == '4': info_employee()
    elif line == '5': info_employee()
    elif line == '6': info_employee()
    elif line == '7': info_employee()
    elif line == '8': info_employee()
    elif line == '9': info_employee()
    elif line == '0': main()
    return


# меню 4) Проекты
def for_projects():
    clear()
    print '--- изменение для Проектов Naumen!'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Добавление операторов на проекты'
    print '--- 2) Удаление всех операторов на проектах'
    print '--- 3) Добавление «Другие участники» на проекты'
    print '--- 4) Удаление «Другие участники» на проектах'
    print '--- 8) Определение UUID списка проектов по именам'
    print '--- 9) Просчет удаления группы номеров в списке Адрес в проекте'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,9)
    if line == '1': add_operators()
    elif line == '2': remove_operators_from_project()
    elif line == '3': add_supervisors()
    elif line == '4': change_supervisors_remove()
    elif line == '6': for_projects()
    elif line == '7': for_projects()
    elif line == '8': get_projects_corebo_from_his_names()
    elif line == '9': set_subtracting()
    elif line == '0': main()
    return

# меню 5) Отделы
def for_departments():
    clear()
    print '--- для Отделов Naumen!'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Определение UUID списка отделов по именам'
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0,1)
    if line == '1': get_departments_corebo_from_his_names()
    elif line == '0': main()
    return


# меню 9) Операции
def operations():
    clear()
    print '--- различные просчеты и инфо'
    print '--- Пожалуйста, выберите режим работы (введите цифру):'
    print '--- 1) Просчет удаления группы номеров set1 из группы номеров set2 (какие номера остаются)'
    print '--- 2) Поиск в AD уволенных Users по ФИО и дате увольнения '
    print '--- 0) Возврат в основное меню\n'
    line = enter_digit(0, 2)
    if line == '1': set_subtracting()
    elif line == '2': AD_searchFiredUsers_byNameAndDateDismissal()
    elif line == '0': main()
    return


# удаление определенных «Другие участники» проекта на группе проектов
def remove_some_other_participants_from_project():
    clear()
    list_errors = []
        # сбор списка пользователей и ролей
    action_message = '--- Ручное удаление «Другие участники»'
    list_other_participants = add_supervisors_2_list_sv_with_check(action_message)
    clear()
        # сбор списка проектов
    action_message = ('--- Введите по одному corebo-идентификатору проекта в каждой новой строке.\n'
                      'В данных проектах будут удалены указанные «Другие участники» (Супервизоры, Менеджеры, ... Все, кроме Операторов)\n'
                      'Отправка пустой строки сигнализирует об окончании ввода.\n'
                      'Пример строки - corebo00000000000obnlna90keonebs\n')
    list_projects = enter_projects_id(action_message)
        # удаление «Другие участники» проекта по каждому Проекту
    max_count = len(list_projects)
    current_count = 1
    for project_id in list_projects:
        project_name = output_project_names(project_id)
        print '\t\t\tProgress ' + str(current_count) + '/' + str(max_count)
        print('--- Проект ' + str(project_id) + "\t" + project_name)
            # преобразование тип переменное с id проекта из str в list
        project_id_list = project_id.split()
            # Удаление «Другие участники» проекта из рассматриваемого Проекта project_id
        for other_participant in list_other_participants:
            other_participant_split = other_participant.split(":")
                # определение id и имени роли данного "Другой участник"
            id_role_of_this_other_participant = other_participant_split[0].strip()
            name_of_role_other_participant = get_role_by_id(id_role_of_this_other_participant)['description']
                # определение login пользователя
            user_login = other_participant_split[1].strip()
            if more_info: print '\t--- пользователь {login} с  ролью {role} ({id_role})  удаляется из проекта {project}  ({id_project}) '.format(login=user_login, role=name_of_role_other_participant, id_role=id_role_of_this_other_participant, project=output_project_names(project_id), id_project=project_id),
                # удаление «Другого участника» проекта из рассматриваемого Проекта project_id_list
            result_error_list = delete_other_participant_from_projects(id_role_of_this_other_participant , user_login, project_id_list)
            if result_error_list != []:
                print '\n\t\t\t--- !!! Ошибки при удалении «Другого участника» проекта {project} ({id_project}) с учеткой {login} с ролью {role} ({id_role}):'.format(login=user_login, role=name_of_role_other_participant, id_role=id_role_of_this_other_participant, project=output_project_names(project_id), id_project=str(project_id))
                for err in result_error_list: print "\t\t\t\t" + str(err)
                print
            else:
                if more_info: print "\t- удалено"
        current_count += 1
        if project_other_participants_list(project_id) != []:
            list_errors.append("Не все указанные «Другие участники» успешно удалены из проекта " + project_id + "! Проверить")
        else:
            print('\n\t\t--------------------------------------------------------------------\n'
                  '\t\tВсе указанные «Другие участники» проекта успешно удалены из проекта!\n'
                  '\t\t--------------------------------------------------------------------\n')
    if list_errors == []:
        print "Из указанного списка Проектов удалены все «Другие участники» проекта!"
    else:
        print ("Из указанного списка Проектов удалены все «Другие участники» проекта, КРОМЕ:")
        for err in list_errors:
            print "\t\t" + str(err)
    print "Программа закрывается."
    return


# чистка списка «Другие участники» проекта на группе проектов
def remove_all_other_participants_from_project():
    clear()
    list_errors = []
        # сбор списка проектов
    action_message = ('--- Введите по одному corebo-идентификатору проекта в каждой новой строке.\n'
                      'В данных проектах будут удалены все прописанные там «Другие участники» (Супервизоры, Менеджеры, ... Все, кроме Операторов).\n'
                      'Отправка пустой строки сигнализирует об окончании ввода.\n'
                      'Пример строки - corebo00000000000obnlna90keonebs\n')
    list_projects = enter_projects_id(action_message)
        # удаление «Другие участники» проекта по каждому Проекту
    max_count = len(list_projects)
    current_count = 1
    for project_id in list_projects:
        project_name = output_project_names(project_id)
        print '\t\t\tProgress ' + str(current_count) + '/' + str(max_count)
        print('--- Проект ' + str(project_id) + "\t" + project_name)
        # преобразование тип переменное с id проекта из str в list
        project_id_list = project_id.split()
        # определение какие «Другие участники» проекта прописаны на Проекте
        list_other_participants_of_project = project_other_participants_list(project_id)
        # Удаление «Другие участники» проекта из рассматриваемого Проекта project_id
        for other_participant in list_other_participants_of_project:
                # определение id и имени роли данного "Другой участник"
            id_role_of_this_other_participant = other_participant['roleId']
            name_of_role_other_participant = get_role_by_id(id_role_of_this_other_participant)['description']
                # определение login пользователя
            user_login = str(other_participant['participantLogin'])
            if more_info: print ('\t--- в проекте удаляется пользователь {user} с ролью {role}').format(user = user_login, role = name_of_role_other_participant),
                # удаление «Другого участника» проекта из рассматриваемого Проекта project_id_list
            result_error_list = delete_other_participant_from_projects(other_participant['roleId'], other_participant['participantLogin'], project_id_list)
            if result_error_list != []:
                print ('\n\n--- !!! Ошибки при удалении «Другого участника» проекта ' + str(user_login) + " с ролью " + str(id_role_of_this_other_participant) + ' из Проекта ' + str(project_id) + ' : ')
                for err in result_error_list: print "\t\t" + str(err)
            else:
                if more_info: print "\t- удалено"
        current_count += 1
        if project_other_participants_list(project_id) != []:
            list_errors.append("Не все «Другие участники» успешно удалены из проекта " + project_id + " ! Проверить")
        else:
            print('\n------------------------------------------------------------\n'
                  ' Все «Другие участники» проекта успешно удалены из проекта!\n'
                  '------------------------------------------------------------\n')
    if list_errors == []:
        print "Из указанного списка Проектов удалены все «Другие участники» проекта!"
    else:
        print ("Из указанного списка Проектов удалены все «Другие участники» проекта, КРОМЕ:")
        for err in list_errors:
            print "\t\t" + str(err)
    print "Программа закрывается."
    return


# API NCC копирование «Другие участники» из другого проекта-источника
def add_supervisors_1_list_sv():
    clear()
    print '--- Копирование супервизоров из другого проекта-источника'
    print '--- Введите идентификатор проекта-источника, с которого будут сохранены все супервизоры. Пример - corebo00000000000obnlna90keonebs\n'
    project_id = enter_one_project_id()
    link = "https://nostname_сервер_NCC/api/v2/projects/" + project_id + "/participants"
    list_sv = []
    list_temp = []
    try:
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        totalPages = response.json()['totalPages']
        for x in range(totalPages):
            response.close()
            linkNew = link + '?page=' + str(x)
            response = requests.get(linkNew, headers=headers, timeout=(1, 3), verify=False)
            list_temp.extend(response.json()['objectsOnPage'])
        response.close()
        title = output_project_names(project_id)
        clear()
        print '--- Проект-источник - ' + title
        for temp in list_temp:
            list_sv.append(temp['roleId'] + ":" + temp['participantLogin'])
            print('> ' + temp['participantLogin'] + " : " + temp['roleId'])
#            print('> ' + temp['roleId'] + ":" + temp['participantLogin'])
        print '\n--- Всего супервизоров на проекте: ' + str(len(list_sv))
        print '--- Все ли верно?'
        print '--- 1) Да, продолжить'
        print '--- 2) Нет, выбрать другой проект-источник\n'
        line  = enter_digit(1, 2)
        if line == '2': return add_supervisors_1_list_sv()
        else: return list_sv
    except Exception as e:
        print '\n---!!!!!!!!!!!!!!!!! Возникла ошибка типа: ' + str(sys.exc_info())
        return add_supervisors_1_list_sv()
    finally:
        if response:
            response.close()


# API NCC чтение списка «Другие участники» проекта (в т.ч. роли и логины)
def project_other_participants_list(project_id):
    try:
        link = "https://nostname_сервер_NCC/api/v2/projects/" + project_id + "/participants"
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()['objectsOnPage']
    except Exception as e:
        print 'Error with api-request project_other_participants_list: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# API NCC добавление Другой участник в Проект
def add_supervisors_request(login, role, project, counter):
    if (counter > max_retries):
        return ('--- Error in def add_supervisors_request: Too much attempts with API-connection with login ' + login)
    link = "https://nostname_сервер_NCC/api/v2/projects/" + project + "/participants"
    data = {
    "participantLogin": login,
    "roleId": role
    }
    try:
        response = requests.post(link, json = data, headers=headers, timeout=(1, 3), verify=False)
        if (response.status_code != 200):
            return "\t\tОШИБКА!!! для логина " + login + ' и роли  ' + role + ' : ' + str(response.status_code)
        else:
            if more_info: return '\t\tсотруднику ' + login + ' назначена роль ' + role + ' в проекте ' + output_project_names(project) + ' (' + project + ')\n'
            else: return ""
    except Exception as e:
#        print('> ' + uuid + ' - ' + role + ' : ' + str(response.type(e)) + ' : ' + str(sys.exc_info()))
        counter += 1
        return add_supervisors_request(login, role, project, counter)
    finally:
        if response:
            response.close()


    # добавление Оператора в Проект


# API NCC удаление «Другого участника» проекта из списка проектов
def delete_other_participant_from_projects(role_in_project_roletype, login, list_projects):
    try:
        list_errors = []
        for project_id in list_projects:
            link = "https://nostname_сервер_NCC/api/v2/projects/" + project_id + "/participants/" + login + "?roleId=" + role_in_project_roletype
            response = requests.delete(link, headers=headers, timeout=(1, 3), verify=False)
            if response.status_code != 200: list_errors.append(response.json())
        return list_errors
    except Exception as e:
        print 'Error with api-request delete_operator_from_projects: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


def add_operators_1_list_op():
    clear()
    print '--- Копирование операторов из другого проекта-источника'
    print '--- Введите идентификатор проекта-источника, с которого будут сохранены все операторы. Пример - corebo00000000000obnlna90keonebs\n'
    list_operators = []
    project_id = enter_one_project_id()
    list_temp = project_operaors_list(project_id)
    if type(list_temp) != list:
        print ('Некорректный вывод операторов, переменная list_temp имеет тип, отличный от list: ' + str(type(list_temp)))
        return add_operators_1_list_op()
    title = output_project_names(project_id)
    clear()


    print '--- Проект-источник - ' + title
    for operator in list_temp:
        list_operators.append(operator['login'])
        print('> ' + operator['login'])

    print '\n--- Всего операторов на проекте: ' + str(len(list_operators))
    print '--- Все ли верно?'
    print '--- 1) Да, продолжить'
    print '--- 2) Нет, выбрать другой проект-источник\n'
    line = enter_digit(1, 2)
    if line == '2':
        clear()
        return add_operators_1_list_op()
    else:
        return list_operators


# API NCC обавление операторов на проекты
def add_operators_request(login, project, counter):
    if (counter > max_retries): return login + " : Too much attempts with API-connection"
    link = "https://nostname_сервер_NCC/api/v2/projects/" + project + "/agents"
    data = {"login":login}
    try:
        response = requests.post(link, json = data, headers=headers, timeout=(1, 3), verify=False)
        if (response.status_code != 200):
            return "ОШИБКА!!! для логин " + login + ' : ' + str(response.status_code)
        else:
            if more_info: return '\t\tОператор ' + login + ' назначен в проект ' + output_project_names(project) + ' (' + project + ')\n'
            else: return ""
    except Exception as e:
        counter += 1
        return add_operators_request(login, project, counter)
    finally:
        if response:
            response.close()


# чистка списка операторов на группе проектов
def remove_operators_from_project():
    clear()
    list_errors = []
        # сбор списка проектов
    action_message = ('--- Введите по одному corebo-идентификатору проекта в каждой новой строке.\n'
                      'В данных проектах будут удалены все прописанные там операторы.\n'
                      'Отправка пустой строки сигнализирует об окончании ввода.\n'
                      'Пример строки - corebo00000000000obnlna90keonebs\n')
    list_projects = enter_projects_id(action_message)
        # удаление Операторов по каждому Проекту
    max_count = len(list_projects)
    current_count = 1
    for project_id in list_projects:
            # определение какие Операторы прописаны на Проекте
        list_operators_of_project = project_operaors_list(project_id)
            # Удаление Операторов из рассматриваемого Проекта project_id
        for oper in list_operators_of_project:
            oper_name = oper['login']
            clear()
            print('--- Проект ' + str(project_id))
            print '\t\t\tProgress ' + str(current_count) + '/' + str(max_count)
            print('\t--- удаляется Оператор ' + str(oper_name))
                # преобразование тип переменное с id проекта из str в list
            project_id_list = project_id.split()
                # удаление Оператора из рассматриваемого Проекта project_id_list
            result_error_list = delete_operator_from_projects(oper_name, project_id_list)
            if result_error_list != []:
                print ('\n\n--- !!! Ошибки при удалении Оператора' + str(oper) + ' из Проекта ' + str(project_id) + ' : ')
                for err in result_error_list: print "\t\t" + str(err)
            current_count += 1
        if project_operaors_list(project_id) != [] : list_errors.append("Не все Операторы успешно удалены из проекта " + project_id + " ! Проверить")
        else: print('\n-------------------------------------------\n'
                    ' Все Операторы успешно удалены из проекта!\n'
                    '-------------------------------------------\n')
    clear()
    if list_errors == []: print "Из указанного списка Проектов удалены все Операторы!"
    else:
        print ("Из указанного списка Проектов удалены все Операторы, КРОМЕ:")
        for err in list_errors:
            print "\t\t" + str(err)
    print "Программа закрывается."
    return


# определение на каких проектах прописан оператор
def determine_projects_at_operator(oper):
    list_projects = []  # список проектов оператора
    data = read_employee_conf(oper)
    try:
        for pr in data['skills']:
            list_projects.append(pr['code'])
    except:
        None
    return list_projects


# API NCC удаление Оператора из списка проектов
def delete_operator_from_projects (oper, list_projects):
    try:
        print "\t\tу Оператора " + str(oper) + " удаляются проекты..."
        list_errors = []
        for porject_id in list_projects:
            link = "https://nostname_сервер_NCC/api/v2/projects/" + porject_id + "/agents/" + oper
            response = requests.delete(link, headers=headers, timeout=(1, 3), verify=False)
            if response.status_code != 200: list_errors.append(response)
        return list_errors
    except Exception as e:
        print 'Error with api-request delete_operator_from_projects: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# сравнение настроек группы сотрудников с образцом
def check_employee_data():
    clear()
    # определение какой логин является образцом
    action_message = ('--- Сравнение настроек группы сотрудников с образцом'\
                     '\n\t\tВведите пожалуйста список логинов сотрудников, '
                      '\n\t\t   данные по которым сравнить с ОБРАЗЦОМ. '
                      '\n\t\t\tПример строки - s.belyakov'
                      '\n\t\tПервый в списке и будет являться ОБРАЗЦОМ '
                      '\n\t\t   (т.е. с его настройками будут сравниваться настройки остальных учеток, указанных в списке)\n')
    list_logins = add_employees_2_list_op(action_message)
    login_sample = list_logins[0]
    data_login_sample = read_employee_conf(login_sample)
    clear()
        # определение свойств логина ОБРАЗЕЦ
    login_sample_uuid = data_login_sample['uuid']  # UUID сотрудника
    login_sample_otdel = data_login_sample['ou']  # отдел в котором прописан сотрудник
    login_sample_roles = sorted(data_login_sample['roles'])  # роли сотрудника
    if login_sample_roles == None: login_sample_roles = get_employees_roles(login_sample)  # если учетка не прописана в проектах,- прописанные ей роли
    login_source_profile = data_login_sample['profile']
    login_sample_roles_in_projects_list = sorted(from_DB_user_active_roles_and_projects(login_sample_uuid))

    print "\t--- Соответствие настроек учеток (все сравниваются с первой учеткой из списка):" \
             "\n\t\t\t\t\t ", u'\u2705', " - данные настройки полностью совпадают" \
             "\n\t\t\t\t\t", "\033[1;31m", u'\u274c', "\033[0m", " - данные настройки в чем-то не совпадают" \
             "\n\n\t\t\t\t\t\t     Отдел\tРоли\tПрофиль\tПроекты\tmailNickname"
    for login in list_logins:
        data_login = read_employee_conf(login)
            # определение свойств проверяемого логина
        login_uuid = data_login['uuid']  # UUID сотрудника
        login_otdel = data_login['ou']  # отдел в котором прописан сотрудник
        login_roles = sorted(data_login['roles'])  # роли сотрудника
        if login_roles == None: login_roles = get_employees_roles(login)  # если учетка не прописана в проектах,- прописанные ей роли
        login_profile = data_login['profile']
            # проверка не является ли эта учетка уже удаленной (removed) в NCC
        if data_login['removed']:login_removed = "login removed   "
        else: login_removed = ""
            # проверка не прописан ли на учетке FMTN
        if (len(data_login['workPhoneNumber']) == 10 and  data_login['workPhoneNumber'].isdigit()) and \
            (len(data_login['homePhoneNumber']) == 4 and  data_login['homePhoneNumber'].isdigit() and int(data_login['homePhoneNumber'][0]) == 4): \
                login_FMTN = "FMTN "  # проверка не прописан ли FMTN номер у сотрудника в NCC
        else: login_FMTN = ""
        login_roles_in_projects_list = sorted(from_DB_user_active_roles_and_projects(login_uuid))
        
            # в AD проверка прописан ли там mailNickname 
        attributes_now = ['mailNickname', 'mail', 'proxyAddresses']  # выводить определенные атрибута
        LDAPConn_entries = check_mailbox_in_AD(login, attributes_now)
        for user_data_fromLDAP in LDAPConn_entries:
            if (user_data_fromLDAP.mailNickname == None or str(user_data_fromLDAP.mailNickname) == ""): mailNickname = "нет mailNickname"
            else: mailNickname = str(user_data_fromLDAP.mailNickname)
        if LDAPConn_entries == []: mailNickname = "УЗ нет в AD"

            # проверки совпадений данных рассматриваемой учетки и ОБРАЗЦА
        if login_otdel == login_sample_otdel: otdel = u'\u2705'
        else: otdel = "\033[1;31m" + u'\u274c' + "\033[0m"
        if login_roles == login_sample_roles: roles = u'\u2705'
        else: roles = "\033[1;31m" + u'\u274c' + "\033[0m"
        if login_profile == login_source_profile: profile = u'\u2705'
        else: profile = "\033[1;31m" + u'\u274c' + "\033[0m"
        if login_roles_in_projects_list == login_sample_roles_in_projects_list: roles_in_projects = u'\u2705'
        else: roles_in_projects = "\033[1;31m" + u'\u274c' + "\033[0m"
        print "\t", login, (18+(25-len(login)))*" ", " ", otdel, "\t ", roles, "\t  ", profile, "\t  ", roles_in_projects, "\t", mailNickname, "\t  ", login_removed, login_FMTN
    return


# копирование свойств сотрудника на группу сотрудников с заменой или добавлением проектов
def synchronization_employees_projects(copy_with_save_aviable_projects):
    clear()
    print '--- Копирование свойств сотрудника на группу сотрудников с заменой проектов'
        # определение с какого логина копировать свойства
    action_message = 'Введите пожалуйста логин сотрудника, свойства которого передать другим сотрудникам. Пример строки - s.belyakov\n'
    login_source = add_employee(action_message)
    data_login_source = read_employee_conf(login_source)         # чтение всех свойств логина с которого копируются свойства
    clear()
        # определение на какие логинаы копировать свойства
    print "\t\tВведите логины сотрудников, на которых надо скопировать свойства выбранного сотрудника\n"
    list_destinations_users = add_employees_2_list_op()
        # определение свойств логина с которого копируются свойства
    login_source_uuid = data_login_source['uuid']  # UUID сотрудника
    login_source_otdel = data_login_source['ou']  # отдел в котором прописан сотрудник
    login_source_roles = data_login_source['roles']  # роли сотрудника
    login_source_profile = data_login_source['profile']
    login_source_roles_in_projects_list = from_DB_user_active_roles_and_projects(login_source_uuid)
        # чтение, определение всех свойств логина на которого копируются свойства и копирование свойств login_source на login_destination
    for login_destination in list_destinations_users:
            # чтение всех свойств логина на которого копируются свойства
        data_login_destination = read_employee_conf(login_destination)
            # определение свойств логина с которого копируются свойства
        login_destination_uuid = data_login_destination['uuid']  # UUID сотрудника
        login_destination_otdel = data_login_destination['ou']  # отдел в котором прописан сотрудник
        login_destination_profile = data_login_destination['profile']
        login_destination_roles_in_projects_list = from_DB_user_active_roles_and_projects(login_destination_uuid)
            # копирование на login_destination параметров login_source
        json_data = {"roles": login_source_roles}       # переназначаются роли
        if login_source_otdel == login_destination_otdel and login_source_profile != login_destination_profile: json_data.update(
            {"profile": str(login_source_profile)})     # проверяется в одном ли отделе прописаны сотрудники, и если да, то синхронизируется профиль
        response = chage_or_remove_employee(login_destination, json_data, 1)  # внесение изменений в login_destination по ролям и профилю
        clear()
        print "\n--- копирование ролей и профиля с ", login_source, " на ", response
                # копирование проектов
        print "--- копирование проектов:"
        common_roles_in_projects = []       # список проектов, которые прописаны и у login_source и у login_destination одновременно
        print "\tсравнение имеющихся проектов у ", login_destination, " и ", login_source, " и удаление ненужных"
        for role_in_project_destination_review in login_destination_roles_in_projects_list:
            role_in_project_destination_projectuuid = role_in_project_destination_review[0]
            role_in_project_destination_projecttitle = role_in_project_destination_review[1]
            role_in_project_destination_roletype = role_in_project_destination_review[2]
                # если у login_source и login_destination роль в проекте совпадает,- изменение не требуется
            if role_in_project_destination_review in login_source_roles_in_projects_list:
                if more_info: print ("\t\tу " + login_destination + " и " + login_source + " проект " + role_in_project_destination_projecttitle + " (" + role_in_project_destination_projectuuid + ") и роль " + role_in_project_destination_roletype + " - совпадают")
                common_roles_in_projects.append(role_in_project_destination_review)
                continue
                 # если не задано сохранить имеющиеся проекты,- удаляем все остальные
            if not copy_with_save_aviable_projects:
                print "\t\tу ", login_destination, " удаляется ненужная роль ", role_in_project_destination_roletype , " в Проекте ", role_in_project_destination_projectuuid
                list_projects = role_in_project_destination_projectuuid.split()  # преобразование номера проекта в list для передачи его в delete_operator_from_projects или delete_other_participant_from_projects
                if role_in_project_destination_roletype == "participaints":
                    request = delete_operator_from_projects(login_destination, list_projects)
                else:
                    request = delete_other_participant_from_projects(role_in_project_destination_roletype, login_destination, list_projects)
                if request != []: print "\t\t\tОшибка: ", request
            # назначение проектов login_source на login_destination
        print "\tназначение проектов ", login_source, " на ", login_destination
        for role_in_project_source in login_source_roles_in_projects_list:
            role_in_project_source_projectuuid = role_in_project_source[0]
            role_in_project_source_projecttitle = role_in_project_source[1]
            role_in_project_source_roletype = role_in_project_source[2]
                # если такая роль в проекте уже есть у login_destination, то пропускаем ее
            if role_in_project_source in common_roles_in_projects:
                if more_info: print ("\t\tпроект " + role_in_project_source_projecttitle + " пропускаем, т.к. он уже есть у " + login_destination)
                continue
                # если у login_source и login_destination роль в проекте совпадает,- изменение не требуется
            if role_in_project_source_roletype == 'participaints':
                sys.stdout.write(add_operators_request(login_destination, role_in_project_source_projectuuid,1))  # добавление Оператора на Проект
            else:
                sys.stdout.write(add_supervisors_request(login_destination, role_in_project_source_roletype,role_in_project_source_projectuuid,1))  # добавление Другой участник на Проект
    print('\n--- Настройки Пользователя ' + login_source + ' скопированы на Пользователей ' + str(list_destinations_users))
    return


# API NCC чтение свойств сотрудника
def read_employee_conf(employee):
    try:
        link = "https://nostname_сервер_NCC/api/v2/employees/" + employee
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        data = response.json()
        if str(data).find("'status': 404") != -1:
            return "такого логина нет"
        else:
            return data
    except Exception as e:
        print 'Error with api-request read_employee_conf: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# API NCC получение списка ролей сотрудника (возвращает list)
def get_employees_roles(login):
    try:
        link = "https://nostname_сервер_NCC/api/v2/employees/" + login + "/role"
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()
    except Exception as e:
        return 'Error with api-reques get_employees_roles: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# API NCC изменение или удаление сотрудника
def chage_or_remove_employee(login, json_data, counter):
    if (counter > max_retries): return login + " : Too much attempts with API-connection"
    link = "https://nostname_сервер_NCC/api/v2/employees/" + login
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




def add_supervisors_to_departments_1_list_dep():
    clear()
    print '--- Копирование доступов в отделы по аналогии с другим супервизором'
    action_message = 'Введите логин супервизора, с которого необходимо скопировать доступы. Пример - d.stetskiy\n'
    login_from = add_employee(action_message)      # ввод логина сотрудника аналогично которому назначить в отделы супервизором
    clear()
    data = read_employee_conf(login_from)   # чтение данных по сотруднику
    title = data['title'].encode('utf-8')
    print('--- Выбран супервизор: ' + title)
    list_deps =  which_departaments_have_user_as_supervisor (login_from)   # вывод списка отделов в которых login_from прописан, как Супервизор
    print '\n--- Все ли верно?'
    print '--- 1) Да, продолжить'
    print '--- 2) Нет, выбрать другого супервизора для доступа к отделам по аналогии\n'
    line = enter_digit(1, 2)
    if line == '2': return add_supervisors_to_departments_1_list_dep()
    else: return list_deps


def add_supervisors_to_departments_request(list_logins, link, counter):
    if (counter > max_retries):
        return ("---  : Too much attempts with API-connection, add_supervisors_to_departments_request()")
    try:
        response = requests.post(link, json = list_logins, headers=headers, timeout=(1, 3), verify=False)
        if (response.status_code != 200):
            return(str(response.status_code))
        else:
            return ''
    except Exception as e:
#        print('> ' + uuid + ' - ' + role + ' : ' + str(response.type(e)) + ' : ' + str(sys.exc_info()))
        counter += 1
        return add_supervisors_to_departments_request(list_logins, link, counter)
    finally:
        if response:
            response.close()


# API NCC добавление Супервизоров в отделы
def add_supervisors_to_departments_2_list_dep():
    clear()
    print '\n--- Ручное добавление Супервизоров в отделы'
    print '--- Введите идентификаторы отделов, по одному в каждой строке. Отправка пустой строки сигнализирует об окончании ввода. Пример строки - corebo00000000000o86206goi70736g\n'
    list_deps = []
    while True:
        l = raw_input('').strip()
        if l == '': break
        elif (l.startswith('corebo') and len(l) == 32): list_deps.append(l.strip())
        else: print('--- Введенная строка не содержит corebo в начале, повторите ввод: ' + str(l) + '\n')

    print '\n--- Введены следующие отделы:\n'
    try:
        link_start = "https://nostname_сервер_NCC/api/v2/ous/"
        for element in list_deps:
            link = link_start + element
            response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
            print(element + ' - ' + response.json()['title'])
    except Exception as e:
        title = 'Ошибка при api-запросе /ous/' + element + ': ' + str(sys.exc_info())

    print '\n--- Все ли верно?'
    print '--- 1) Да, продолжить'
    print '--- 2) Нет, переписать список отделов\n'
    line = enter_digit(1, 2)
    if line == '2': return add_supervisors_to_departments_2_list_dep()
    else: return list_deps

# API NCC установка праздничного расписания на проекты
def add_holidays_request(list_projects,list_holidays):
    link_start = 'https://nostname_сервер_NCC/api/v2/projects/'
    link_end = '/schedule'

    json_data = {}
    for i in range(len(list_projects)):
        # link = link_start + list_projects[i] + link_end   # удалить т.к. вроде не нужно
        counter = 1
        while (counter <= max_retries):
            try:
                link = link_start + list_projects[i] + link_end
                response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
                if (response.status_code != 200):
                    print(str(list_projects[i]) + ': API-запрос вернул не неверный результат - ' + str(response.status_code) + ': ' + str(response.text))
                    break
                else:
                    list_from_get = response.json() # Получаем лист с dict-ами текущего расписания
                    list_work_schedule = [] # Для сохранения текущего рабочего расписания
                    list_for_post = [] # Для формирования листа с dict-ами нового расписания
                    for el in range(len(list_from_get)): # Сохраняем в новый лист текущее расписание, если в нем задействовано 5 и более дней недели
                        if ('"restDay": false,' in json.dumps(list_from_get[el]) and '"ruleType": "DAY_OF_WEEK"' in json.dumps(list_from_get[el]) and len(list_from_get[el]['parameters']) > 4): list_for_post.append(list_from_get[el])
                    if len(list_for_post) == 0:
                        print(str(list_projects[i]) + ': не найдено рабочего расписания для проекта, пропускаем его в скрипте')
                        break
                    list_work_schedule.extend(list_for_post) # чтобы можно было достать начало рабочего дня из рабочего расписании
                    for el in list_holidays:    # обрабатываем кажду строчку введенного праздничного расписания
                        el_list = el.split(' ')
                        if (len(el_list) == 2): # Полный выходной день, создаем нужный dict
                            line = {"ruleType": "FIXED_DATE", "restDay": True, "timeFrom": "00:00", "parameters": [el_list[1]], "timeTo": "00:00"}
                            list_for_post.append(line)
                        if (len(el_list) == 3): # Неполный рабочий день с учетом начала дня из текущего рабочего расписания, создаем нужный dict
                            for i2 in range(len(list_work_schedule)):
                                line = {"ruleType": "FIXED_DATE", "restDay": False, "timeFrom": list_work_schedule[i2]['timeFrom'], "parameters": [el_list[1]], "timeTo": el_list[2]}
                                list_for_post.append(line)
                        if (len(el_list) == 4): # Неполный рабочий день с указанием начала дня, создаем нужный dict
                            line = {"ruleType": "FIXED_DATE", "restDay": False, "timeFrom": el_list[2], "parameters": [el_list[1]], "timeTo": el_list[3]}
                            list_for_post.append(line)

                    response = requests.post(link, json = list_for_post, headers=headers, timeout=(1, 3), verify=False)
                    print(str(list_projects[i]) + ' : ' + u'\u2713')
                    break
            except Exception as e:
                if (counter == max_retries): print ('Возникла ошибка API-запроса на проекте ' + str(list_projects[i]) + '. Ошибка : ' + str(type(e)) + ' : ' + str(sys.exc_info()))
                counter += 1
                continue
            finally:
                if response:
                    response.close()


# API NCC получение данных по роли по ее ID (выдает dict {uuid, id, description, system, privileged, softPhoneRole})
def get_role_by_id(id):
    try:
        link = "https://nostname_сервер_NCC/api/v2/roles/" + id
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()
    except Exception as e:
        return 'Error with api-reques get_system_role_by_id: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# удаление проектов у Оператора
def delete_projects_from_operator():
    clear()
        # составление списка операторов, у которых надо удалить проекты
    print "\t\tУдаление всех проектов у операторов\n"
    list_operators = add_employees_2_list_op()
        # работа с полученным списком Операторов
    max_count = len(list_operators)
    current_count = 1
    clear()
    for oper in list_operators:
        print '\n\t\t\tProgress ' + str(current_count) + '/' + str(max_count)
        print('--- Оператор ' + oper)
          # определение на каких проектах прописан оператор
        list_projects = determine_projects_at_operator(oper)
          # удаление Оператора из всех проектов, где он был прописан
        if list_projects == []:
            print "\t\tОператору не назначены проекты"
            result = []
        else:
            result = delete_operator_from_projects(oper, list_projects)
        if result != []:
            print ('\n\n--- !!! Ошибки при удалении проектов у Оператора ' + str(oper))
            for err in result: print "\t\t" + str(err)
        current_count += 1
    print('\n--- У пользователей успешно удалены все проекты, в которых они участвовали в роли Оператор!\nПрограмма закрывается.')
    return


# вывод UUID (corebo...) проектов по именам проектов
def get_projects_corebo_from_his_names():
    # ввод имён проектов
    action_message = ('--- Введите пожалуйста имена проектов, для которых надо определить UUID (corebo...)\n'
                      '\t\t(будут найдены UUID проектов с точным совпадением по введённым именам)\n'
                      '\tОтправка пустой строки сигнализирует об окончании ввода.\n'
                      '\tПример строки: 1_Входящие звонки Самолет Плюс-1\n---')
    search_list = enter_data_list (action_message, True)
    all_projects_data = from_DB_get_all_projects()  # получение списка всех Проектов (UUID, Title) в системе
    print ('UUID (corebo) указанных проектов:' )
    result_corebos_list = []    # список corebo проектов имена которых найдены в системе
    # поиск и отображение данных по проектам с именами, которые есть в системе
    for project_data in all_projects_data:
        if project_data[1] in search_list:
            print "\t"+ project_data[0] + "\t" + project_data[1]
            result_corebos_list.append(project_data[0])
    # поиск и отображение данных по проектам с неверными именами (которых нет в системе)
        # Создаем множество всех вторых элементов из all_projects_data
    all_projects_data_2elements = set()
    for item in all_projects_data:
        if len(item) > 1: all_projects_data_2elements.add(item[1])   # с защитой от некорректных данных (если элемент короче 2)
        # поиск и отображение данных по проектам с неверными именами
    for project_data in search_list:
        if project_data not in all_projects_data_2elements:
            print "\tв системе нет проекта с таким именем" + "\t" + project_data
    print ('\nсписок UUID для копирования:' )
    for corebo in result_corebos_list:
        print corebo
    return


# вывод UUID (corebo...) отделов по именам проектов
def get_departments_corebo_from_his_names():
    # ввод имён отделов
    action_message = ('--- Введите пожалуйста имена отделов, для которых надо определить UUID (corebo...)\n'
                      '\t\t(будут найдены UUID отделов с точным совпадением по введённым именам)\n'
                      '\tОтправка пустой строки сигнализирует об окончании ввода.\n'
                      '\tПример строки: ОПТ Select\n---')
    search_list = enter_data_list (action_message, True)
    all_departments_data = from_DB_get_all_departments()  # получение списка всех Отделов (UUID, Title) в системе
    print ('UUID (corebo) указанных отделов:' )
    result_corebos_list = []    # список corebo отделов имена которых найдены в системе
    # поиск и отображение данных по отделам с именами, которые есть в системе
    for department_data in all_departments_data:
        if department_data[1] in search_list:
            print "\t"+ department_data[0] + "\t" + department_data[1]
            result_corebos_list.append(department_data[0])
    # поиск и отображение данных по отделам с неверными именами (которых нет в системе)
        # Создаем множество всех вторых элементов из all_departments_data
    all_departments_data_2elements = set()
    for item in all_departments_data:
        if len(item) > 1: all_departments_data_2elements.add(item[1])   # с защитой от некорректных данных (если элемент короче 2)
        # поиск и отображение данных по проектам с неверными именами
    for department_data in search_list:
        if department_data not in all_departments_data_2elements:
            print "\tв системе нет отдела с таким именем" + "\t" + department_data
    print ('\nсписок UUID для копирования:' )
    for corebo in result_corebos_list:
        print corebo
    return


# API NCC чтение списка проектов в системе Наумен
def read_system_projects_list():
    try:
        link = "https://nostname_сервер_NCC/api/v2/projects/"
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        data = response.json()
        return data
    except Exception as e:
        print 'Error with api-request read_system_projects_list ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# API NCC определение имени проекта по его ID
def output_project_names(project_id):
    try:
        link = "https://nostname_сервер_NCC/api/v2/projects/" + project_id
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()['title'].encode('utf-8')
    except Exception as e:
        return 'Error with api-reques output_project_names: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# запрос в БД на получение данных из таблиц mv_incoming_call_project и mv_outcoming_call_project полного списка Проектов системы КЦ Наумеен
def from_DB_get_all_projects():
    SQLRequest = """SELECT uuid, title FROM mv_incoming_call_project UNION ALL SELECT uuid, title FROM mv_outcoming_call_project"""
    result = read_data_DB(SQLRequest)
    return result


# запрос в БД на получение данных из таблицы mv_ou полного списка Отделов системы КЦ Наумеен
def from_DB_get_all_departments():
    SQLRequest = """SELECT uuid, title FROM mv_ou"""
    result = read_data_DB(SQLRequest)
    return result


# запрос в БД на получение данных из таблицы mv_participant_history списка Проектов в которых сейчас участвует Пользователь (projectuuid, projecttitle), и ролей, в которых он там находится (roletype, roletitle) (но Роль 'Author' исключается)
def from_DB_user_active_roles_and_projects(login_uuid):
    SQLRequest = """SELECT projectuuid, projecttitle, roletype, roletitle FROM mv_participant_history WHERE personuuid = '{login_source_uuid}' and roletype != 'Author' and enddate is null""".format(
        login_source_uuid=login_uuid)
    result = read_data_DB(SQLRequest)
    return result


# API NCC вывод инфо в каких отделах login прописан как Супервизор. Выводит на экран и возвращает список этих отделов
def which_departaments_have_user_as_supervisor (login):
    print('--- Отделы, в которых пользователь является супервизором:\n')
    list_deps = []
    try:
        link = "https://nostname_сервер_NCC/api/v2/ous"
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        list_ous = response.json()['items']
        for element in list_ous:
            if login in element['supervisors']:
                print (element['uuid'] + ' - ' + element['title'])
                list_deps.append(element['uuid'].encode('utf-8'))
        return list_deps
    except Exception as e:
        title = 'Ошибка при api-запросе which_departaments_have_user_as_supervisor: ' + str(sys.exc_info())
    finally:
        if response:
            response.close()


# ввод логина одного сотрудника с подтверждением ввода и проверка, что они есть в системе
def add_employee (action_message):
    print action_message
    login = raw_input('').strip()
    if login == "": return add_employee (action_message)  # запуск модуля заново, если ничего не ввели
        # проверка, что введены верные данные
    if read_employee_conf(login) == "такого логина нет":  # проверка, что такие logins в системе есть
        print "\t\tневерный ввод логина ", login, " или такой учетки в системе нет!\n"
        return add_employee (action_message)
    login_data = read_employee_conf(login)
    login_with_name = (str(login_data['title'] + " (" + login + ")"))  # добавление имени пользователя к учетке
    if not initiator_check_entered_data(login_with_name):  # подтверждение от инициатора, что ввод верен
        return add_employee(action_message)
    else:
        return login


# ввод списка логинов сотрудников и проверка, что они есть в системе NCC, и запрашивается подтверждение у инициатора
def add_employees_2_list_op(action_message = ""):
    if action_message == "": action_message = ('--- Введите по одному логину в каждой новой строке.\n'
                      '\tОтправка пустой строки сигнализирует об окончании ввода.\n'
                                           '\t\tПример строки - its.primer\n')
    list_employees = enter_data_list(action_message, False)
    list_sv_with_names = []         # список логинов с указанием имён
    for i, login in enumerate(list_employees, 1):                                         # проверка, что введены верные данные,- такие logins в системе есть. И добавление имени учетки.
        login_data = read_employee_conf(login)                          # получение данных по логину
        if login_data  == "такого логина нет":                # проверка, что такие logins в системе есть
            print "\t\tневерный ввод логина ", login, " или такой учетки в системе NCC нет!\n"
            press_enter()
            return add_employees_2_list_op(action_message)
        list_sv_with_names.append(str(i) + ") " + str(login_data['title'] + " (" + login + ")"))            # добавление имени пользователя к учетке
    print '\n--- Введены учетки следующих пользователей:'
    if not initiator_check_entered_data(list_sv_with_names): return add_employees_2_list_op(action_message)     # подтверждение от инициатора, что ввод верен
    else: return list_employees


# ручной ввод списка «Другие участники»
def add_supervisors_2_list_sv(action_message):
    clear()
    print action_message
    print ('--- Введите по одной паре значений <идентификатор_роли>:<логин> в каждой новой строке (кроме идентификатора роли Operator)\n'
           '\t\t\t <идентификатор_роли> можно узнать из раздела "Настройки пользовательских ролей" на\n'
           '\t\t\t\tстранице https://nostname_сервер_NCC/published?uuid=corebo00000000000nbu8u3uilgr523g&activeComponent=Settings\n'
           '\t\tОтправка пустой строки сигнализирует об окончании ввода. Пример строки - Supervisor:d.stetskiy\n')
    list_sv = []
    while True:
        sv = raw_input('')
        if sv == '': break
        elif (':' in sv): list_sv.append(sv.strip())
        else: print('--- Введенная строка не содержит разделитель ":", повторите ввод: ' + str(sv) + '\n')
    if not initiator_check_entered_data(list_sv): return add_supervisors_2_list_sv(action_message)     # подтверждение правильного ввода от Пользователя
    else: return list_sv


# ручной ввод списка «Другие участники» с проверкой их наличия в системе
def add_supervisors_2_list_sv_with_check(action_message):
    list_sv = add_supervisors_2_list_sv(action_message)
    for role_and_login in list_sv:
        role_and_logi_split = role_and_login.split(":")
            # определение id роли и login данного пользователя
        id_role = role_and_logi_split[0].strip()
        user_login = role_and_logi_split[1].strip()
            # определение, что такой логин есть в системе
        if id_role == "Operator":
            print "\t\tпо роли Operator в этом пункте скрипт не срабатывает! Для работы с Операторами в меню скрипта есть отдельный раздел.\n"
            press_enter()
            return add_supervisors_2_list_sv_with_check(action_message)
        if read_employee_conf(user_login) == "такого логина нет":
            print "\t\tневерный ввод логина ", user_login, " или такой учетки в системе нет!\n"
            press_enter()
            return add_supervisors_2_list_sv_with_check(action_message)
        if id_role not in get_employees_roles(user_login):
            print "\t\tроли c ID ", id_role, " у сотрудника ", user_login, " нет!\n"
            press_enter()
            return add_supervisors_2_list_sv_with_check(action_message)
    return list_sv


# ввод одного ID проекта
def enter_one_project_id():
    while True:
        project_id = raw_input('')
        project_id = project_id.strip()
        if (project_id.startswith('corebo') and len(project_id) == 32): break
        else: print('--- Введенная строка неверная, повторите ввод: ' + str(project_id))
    return project_id


# ввод списка ID проектов (UUID) и подтверждение от инициатора, что список верен
def enter_projects_id(action_message):
    print action_message
    list_projects = []
    while True:
        project_id = raw_input('').strip()
        if project_id == '':
            break
        elif (project_id.startswith('corebo') and len(project_id) == 32):
            list_projects.append(project_id)
        else:
            print '--- Введен некорректный идентификатор проекта: ' + project_id
    clear()
    print('--- Введенные идентификаторы проектов:')
    for project_id in list_projects:
        project_name = output_project_names(project_id)
        print('> ' + project_id + ' - ' + project_name)
    print '\n--- Всего идентификаторов проектов: ' + str(len(list_projects))
    print '--- Все ли верно?'
    print '--- 1) Да, продолжить'
    print '--- 2) Нет, переписать список проектов, на которых надо назначить супервизоров\n'
    line = enter_digit(1, 2)
    if line == '2': return enter_projects_id(action_message)
    else: return list_projects


# ввод любых значений (list) и (если confirmation = True) подтверждение от инициатора, что список верен
def enter_data_list(action_message, confirmation=False):
    clear()
    print action_message
    list_data = []
    while True:
        entered = raw_input('').strip()
        if entered == '':
            if list_data == []:
                return enter_data_list(action_message, confirmation)    # запуск модуля заново, если ничего не ввели
            break
        else: list_data.append(entered)
    if confirmation:
        clear()
        print('--- Вы ввели:')
        for i, next_data in enumerate(list_data, 1):
            print('> ' + str(i) + ') ' + next_data )
        print '--- Все ли верно?'
        print '--- 1) Да, продолжить'
        print '--- 2) Нет, переписать список\n'
        line = enter_digit(1, 2)
        if line == '2': return enter_data_list(action_message, confirmation)
        else: return list_data
    return list_data


# ввод строки (string)
def enter_string(action_message):
    try:
        value = raw_input(action_message).strip()
        if value == "":
            print "\t\tведите пожалуйста данные\n"
            return enter_string(action_message)  # запуск модуля заново, если ничего не ввели
        return value
    except Exception as e:
        print(u"Ошибка в модуле enter_string(action_message): {}".format(str(e)))
        sys.exit()


# ввод даты
def enter_data(action_message):
    try:
        date_str = enter_string(action_message)
        termination_date = parse_date(date_str)
        return termination_date
    except ValueError as e:
        print(u"Ошибка: {}".format(str(e)))
        return enter_data(action_message)    # запуск модуля заново, если ничего не ввели
    except Exception as e:
        print(u"Ошибка при вводе даты (enter_data(action_message): {}".format(str(e)))
        return enter_data(action_message)    # запуск модуля заново, если ничего не ввели


# вывод инфо в формате Excel  (предварительно ...TAB... поменять на \t d notepad1++ )
def out_table_format_excel (header, data, data_to_be_shown):
    """
    Выводит указанные данные (key values) из dict в виде таблицы, которая корректно отображается в Excel
    Args:
        header: (str) Заголовок таблицы и заголовки столбцов
        data: (list из dict) Данные
        data_to_be_shown: (list) Что из data показать в таблице
    """
    print header
    for i, string in enumerate(data, 1):
        print(u"\"" + str(i)),
        for position in data_to_be_shown:
            if string[position]: print  ("\"" + str(string[position])),
            else: print  ("\""),
        print
    return


# API NCC чтение списка операторов проекта (со всему параметрами, а не только логины)
def project_operaors_list(project_id):
    try:
        link = "https://nostname_сервер_NCC/api/v2/projects/" + project_id + "/agents"
        response = requests.get(link, headers=headers, timeout=(1, 3), verify=False)
        return response.json()['agents']
    except Exception as e:
        print 'Error with api-request project_operaors_list: ' + str(sys.exc_info())
        return project_operaors_list(project_id)
    finally:
        if response:
            response.close()


# процесс проверки в AD есть ли почтовые ящики у группы пользователей
def check_mailboxes(user_list):
    attributes_now = ['mailNickname', 'mail', 'proxyAddresses']  # выводить определенные атрибута
    for user in  user_list:
        LDAPConn_entries = check_mailbox_in_AD(user, attributes_now)
        user_data_is_there = "-no-"
        for user_data_fromLDAP in LDAPConn_entries:
            if (user_data_fromLDAP.mail != None or str(user_data_fromLDAP.mail) != "") \
                and (user_data_fromLDAP.mailNickname != None or str(user_data_fromLDAP.mailNickname) != "") \
                and (("smtp:" + str(user_data_fromLDAP.mail)) in user_data_fromLDAP.proxyAddresses or ("SMTP:" + str(user_data_fromLDAP.mail)) in user_data_fromLDAP.proxyAddresses):
                user_data_is_there = "в AD данные по e-mail указаны - " + str(user_data_fromLDAP.mail)
            else:
                user_data_is_there = (
                        "в AD нет данных по e-mai\tuser_data_fromLDAP.mail = " + str(user_data_fromLDAP.mail) \
                        + "\tили user_data_fromLDAP.mailNickname = " + str(user_data_fromLDAP.mailNickname) \
                        + "\tили user_data_fromLDAP.proxyAddresses = " + str(user_data_fromLDAP.proxyAddresses))
        if LDAPConn_entries == []: user_data_is_there = "эта УЗ не найдена в AD"
        print ("\t" + user + (39 - len(user))*" " + user_data_is_there)


# поиск в AD списка Users (search_list) по тому, что прописано (или содержится) в поле displayName (выводимое имя) (имя, фамилия, отчество, или их часть, - по указаннному сочетанию символов, что прописаны)
def AD_search_users_byName(search_list):
    """
        + выводится сколько значений найдено выводится на экран
    Args:
        search_list: (list) имена, которые искать в AD displayName)
    Returns:
        finded_users_info_byName: (list) там найденные данные с указанием Строка поиска изначально
    """
    finded_users_info_byName = []
    try:
        for search_bar in search_list:
            users = search_users_in_AD_byName_and_maybeDates(search_bar)      # поиск УЗ в AD по указанному имени
            print(u"------- По заданной Строке поиска '" + str(search_bar) + "' в AD найдено: {} записей".format(len(users)))
            for user in users:                      # преобразование полученных данных в list
                # определение в каких Группах NCC_.... прописана УЗ
                user['search_bar'] = search_bar   # добавление в результат поиска заданной пользователем строки поиска (search_bar)
                finded_users_info_byName.append(user) # в list с именем finded_users_info сохраняются найденные и преобразоавнные данные с указанием search_bar
    except Exception as e:
        print(u"Ошибка в модуле AD_search_users_byName(search_list): {}".format(str(e)))
        exit(1)
    return finded_users_info_byName


# поиск пользователей в AD по имени (displayName) и (если этот параметр указан) дате увольнения (accountExpires) +- 3 дня
def search_users_in_AD_byName_and_maybeDates(name, termination_date=None):
    """
         (--- по одному заданному параметру AD вполне может быть найдено несколько записей! ---)
   Args:
        name: имя для поиска (частичное совпадение по displayName)
        termination_date: (если этот параметр указан) дата увольнения (datetime)
    Returns:
        dict: найденные пользователи
    """

    # Подготовка имени для фильтра
    ''' Формирование фильтра поиска
    1. Частичное совпадение по displayName
    2. (если задана дата) Фильтр по accountExpires (Срок действия) в целочисленном формате
    '''

    # преобразование указанного пользователем имени для поиска - escape_filter_chars возвращает unicode, если вход unicode
    name = escape_filter_chars(name)

    if termination_date:  # если задано termination_date
        # Расчет интервала ±3 дня
        start_date = termination_date - timedelta(days=3)
        end_date = termination_date + timedelta(days=3)

        # Корректируем время: start_date в 00:00:00, end_date в 23:59:59
        start_dt = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_dt = end_date.replace(hour=23, minute=59, second=59, microsecond=0)

        # Преобразуем даты в целые числа (FileTime) для фильтра LDAP
        date_from_int = datetime_to_filetime(start_dt)
        date_to_int = datetime_to_filetime(end_dt)

        # ВАЖНО: accountExpires сравнивается как целое число
        search_filter = u"""
            (&
                (displayName=*{name}*)
                (accountExpires>={date_from})
                (accountExpires<={date_to})
            )
		    """.format(name=name, date_from=date_from_int, date_to=date_to_int)
    else:  # если не задано termination_date
        search_filter = u"""
            (&
                (displayName=*{name}*)									   
            )
            """.format(name=name)
    # поиск в AD
    try:
        # атрибуты поиска пользователей
        search_attributes = [
            u'displayName',  # Выводимое имя
            u'givenName',          # имя
            u'sn',              # (surname) фамилия
            u'sAMAccountName',  # УЗ пользователя
            u'userPrincipalName',  # Principal name
            u'distinguishedName',   # (DN) уникальный путь к объекту в иерархии каталога Active Directory
            u'mail',  # email
            u'memberOf',  # в каких Группах			 
            u'accountExpires',  # Срок действия учетной записи
            u'whenCreated',  # Дата создания
        ]
        LDAPConn_entries = search_in_AD(search_filter, search_attributes)  # запуск поиска в AD
        results = analysis_info_from_AD(LDAPConn_entries)  # анализ результатов поиска в AD
        return results
    except Exception as e:
        raise Exception(u"Ошибка в модуле search_users_in_AD_byName_and_maybeDates(name, termination_date): {}".format(str(e)))


# Сбор требуемых результатов поиска в AD
def analysis_info_from_AD(LDAPConn_entries):
    results = []
    if LDAPConn_entries:
        for entry in LDAPConn_entries:
            user_data = {}
            try:
                # Список требуемых ключей из общего списка entry
                keys_to_copy = ['displayName', 'givenName', 'sn', 'userPrincipalName', 'sAMAccountName', 'distinguishedName', 'memberOf', 'mail', 'whenCreated', 'accountExpires']
                # Копирование эти ключей и значений в новый словарь user_data
                for item in entry:
                    if item.key in keys_to_copy:
                        user_data[item.key] = item.value if item.key else 'Не указан'
                        if item.key == 'accountExpires': user_data['accountExpires'] = date_processing (user_data['accountExpires'])  # преобразование в нужный вид даты увольнения (если она не имеет значение 'Не указано')
                results.append(user_data)           # добавление полученных данных в list c результатами
            except AttributeError as ae:
                print u"Предупреждение: Атрибут не найден в записи: {}".format(str(ae))
                continue
    return results


# проверка в AD есть ли почтовые ящики у УЗ
def check_mailbox_in_AD(user, attributes_now):
    try:
        findingUserPrincipalName = user + "@SD.LOCAL"
        ldapfilter = '(&(objectClass=person)(userPrincipalName=%s))' % findingUserPrincipalName # показывает данные по конкретному пользователю
        LDAPConn_entries = search_in_AD(ldapfilter, attributes_now)    # запуск поиска в AD
        return LDAPConn_entries
    except Exception as e:
        print '\n\tВозникла ошибка d модуле check_mailbox_in_AD(user, attributes_now): ', str(sys.exc_info())
        return 'Возникла ошибка d модуле check_mailbox_in_AD(user, attributes_now): ', str(sys.exc_info())


# AD: подключение, поиск пользователей по указанным параметрам, возврат данных (list), и отключение от AD
def search_in_AD(ldapfilter, search_attributes):
    """
    Подключение к AD, поиск пользователей, и возврат данных, и отключение от AD.

    :param ldapfilter: LDAP-фильтр для поиска
    :param search_attributes: Список атрибутов для возврата
    :return: Список записей (entries) или пустой список при отсутствии результатов
    :raises Exception: При критических ошибках подключения или поиска
    """
    LDAPConn = None
    try:
        # Проверка входных параметров
        if not all([ldaphost, ldapuser, ldappass, ldaproot]):
            raise Exception(u"Не все параметры подключения заданы")
        if not ldapfilter:
            raise Exception(u"LDAP-фильтр пуст, поиск может вернуть все записи")
        if not search_attributes:
            raise Exception(u"Список атрибутов пуст, будут возвращены все доступные атрибуты")
        # Подключение к серверу
        LDAPServer = Server(ldaphost, get_info=ALL)
        # Создание соединения
        LDAPConn = Connection(LDAPServer, user=ldapuser, password=ldappass, auto_bind=True, auto_referrals=False)
        # Проверка состояния соединения
        if not LDAPConn.bound:
            raise Exception(u"Ошибка аутентификации в AD: {}".format(LDAPConn.result))
            # Выполнение поиска
        LDAPConn.search(search_base=ldaproot, search_filter=ldapfilter, search_scope=SUBTREE,
                        attributes=search_attributes, get_operational_attributes=False)
        # Возврат полученных данных
        return LDAPConn.entries
    except Exception as e:
        # вывести дополнительную информация об ошибке подключения (если она есть)
        if LDAPConn and hasattr(LDAPConn, 'result'):
            raise Exception(u"Ошибка в модуле search_in_AD(ldapfilter, search_attributes)" + str(e) + "\nДетали ошибки LDAP: {}".format(LDAPConn.result))
        else:
            raise Exception(u"Ошибка в модуле search_in_AD(ldapfilter, search_attributes): {}".format(str(e)))
    finally:
        # Гарантированное закрытие соединения
        if LDAPConn:
            try:
                if LDAPConn.bound:
                    LDAPConn.unbind()
                else:
                    print (u"LDAP-соединение не было установлено (bound=False)")
            except Exception as e:
                raise Exception(u"Ошибка при закрытии LDAP-соединения: {}".format(str(e)))
        else:
            print (u"LDAP-соединение не было создано (None)")


# для обхода того, что в AD, бывает, указаны даты before 1900, или в поле вообще не дата (а другой тип), - что не понимает модуль datatime
def date_processing (date):
    try:
        if date and date != "Не указано" and date is not None:
            clean_date_str = str(date).split('+')[0]
            clean_date_str = str(clean_date_str).split('.')[0]
            if int(clean_date_str[0:4]) < 1900:
                clean_date_str = str("1900" + clean_date_str[4:])
            return datetime.strptime(clean_date_str, '%Y-%m-%d %H:%M:%S').strftime('%d.%m.%Y')
        else: return "Не указано"
    except Exception as e:
        print(u"Ошибка вычисление clean_date_str в модуле date_processing (date): {}".format(str(e)))


# проверка-подтверждение от инициатора, что ввод значений(я) верны. Предварительно выводит список полученных значений на экран
def initiator_check_entered_data(data):
    if type(data) != list : data = data.split("~-foeFullNameToList-~")         # преобразование тип переменной в list (если проверяется только одна позиция)
    for unit in data: print('> ' + unit)
    print '\n--- Всего введено: ' + str(len(data)) + ' позиций'
    print '\n--- Все ли верно?'
    print '--- 1) Да, продолжить'
    print '--- 2) Нет, переписать список\n'
    line = enter_digit(1, 2)
    if line == '1': return True
    else: return False


# выбор пункта меню
def enter_digit(startDigit, endDigit):
    while True:
        digit = raw_input('')
        if (digit.isdigit()):
            if (int(digit) >= startDigit and int(digit) <= endDigit): return digit
            else: print('--- Введенная цифра неверная, повторите ввод: ' + str(digit))
        else:
            print('--- Введена не цифра: ' + str(digit))


# ввод и вычитание set2 bp set1
def set_subtracting():
    clear()
    print ("--- Производит операцию вычитание числового множества (set2) из множества (set1)"
           "\n\t\tИспользуется формат SET - значит в множестве не может быть повторяющихся значений."
           "\n\n\tРассматриваемый материал (set1 и set2) вводится строками, которые потом будут преобразованы в массивы, из содержащихся в них цифр\n" + "-"*99 + "\n")
    try:
        # ввод с клавиатуры множества из которого удалить
        action_message = ("Введите пожалуйста множество из которого вычесть (set1)"
                          "\n\t(ожидается строка, которая потом будет преобразована в массив SET (т.е. без повторов), из содержащихся в ней цифр."
                          "\n\tВсе не цифры будут восприниматься, как разделители элементов):\n")
        set1 = enter_string(action_message)
        set1 = definition_set_of_digits(set1)

        # ввод с клавиатуры множества который удалить из введенного set1
        action_message = ("\nВведите пожалуйста множество (set2) которое вычесть из введенного set1"
                          "\n\t(ожидается строка, которая потом будет преобразована в массив SET (т.е. без повторов), из содержащихся в ней цифр."
                          "\n\tВсе не цифры будут восприниматься, как разделители элементов):\n")
        set2 = enter_string(action_message)
        set2 = definition_set_of_digits(set2)

        # вычисление и вывод результата
        print ("-" * 99 + "\nИмеем:\n\tиз множества\n\t\t" + str(set1) + "\n\tкоторое содержит " + str(len(set1)) + " элементов"
                         "\n\n\tвычесть множество\n\t\t" + str(set2) + "\n\tкоторое содержит " + str(len(set2)) + " элементов")

        result = set1 - set2

        # вывод отсортированного результата в формате поля Адрес проекта NCC
        sorted_result = sorted([int(q) for q in result])
        print ("\nПолучаем:\n\t" + str(sorted_result) + "\n\tкоторое содержит " + str(
            len(sorted_result)) + " элементов")

        # вывод в формате для поля Адрес проекта NCC
        print ("\nи в формате для поля Адрес проекта NCC")
        for q in sorted_result:
            print (str(q) + "; "),

    except Exception as e:
      print ('\n\tОшибка моделя # ввод и вычитание set2 bp set1 (set_subtracting()) ' + str(sys.exc_info()))
      sys.exit()

    return


# получение из строки массива цифр set с учетом, что любая группа символов (или 1 символ) между цифрами является разделителем
def definition_set_of_digits (string):
    # Разбиваем полученную строку на list, состоящий из цифр (любая группа символов (или символ) между цифрами является разделителем).
    parts = re.split(r'[^0-9]+', string)
    # Фильтруем пустые элементы и убираем лишние пробелы
    numbers = [part for part in parts if part]
    # возвращаем SET из полученного list
    return set(numbers)


# поиск и инфо в AD по ФИО
def searchUsers_byName_in_AD():
    action_message = u"=" * 99 + (u"\nПоиск пользователей в AD по ФИО"
                                  u"\n\tИщет Users в AD по тому, что прописано (содержится) в поле displayName (выводимое имя)"
                                  u"\n\t\t\t(имя, фамилия, отчество (если оно там прописано), - по указанному сочетанию группы символов)"
                                  u"\n\t\tПо найденному выдает данные:"
                                  u"\n\t\t\t- displayName (выводимое имя)"
                                  u"\n\t\t\t- givenName (имя)"
                                  u"\n\t\t\t- surname (фамилия)"
                                  u"\n\t\t\t- sAMAccountName (УЗ)"
                                  u"\n\t\t\t- Principal Name (principalName)"
                                  u"\n\t\t\t- distinguishedName (DN)"
                                  u"\n\t\t\t- email"
                                  u"\n\t\t\t- memberOf (в каких Группах )"
                                  u"\n\t\t\t- whenCreated (время создания УЗ)"
                                  u"\n\t\t\t- Срок действия учетной записи (в формате ДД.ММ.ГГГГ)"
                                  u"\n\nВведите имена для поиска в AD (по одному в каждой новой строке)."
                                  u"\n\t\tОтправка пустой строки сигнализирует об окончании ввода."
                                  u"\n\t\tПример строки - Беляков Серг (будет сделан поиск записей, в которых есть сочетание 'беляков серг' )  : ")
    search_list = enter_data_list(action_message, True)  # ввод списка имен
    print "\t...в процессе - ждите ..."
    finded_users_info = AD_search_users_byName(search_list)  # поиск в AD данных по сотрудникам по списку

    # вывод на экран найденной инфо в форматы для Excel
    header = ("\n" * 2 + "=" * 34 + "\nНайденная инфо:\n\t\t(лучше скопировать таблицу ниже в Excel,\n\t\t но предварительно поменять \" на \\t в notepad1++ или при чтении в Exccel)\n\n\"\"   Строка поиска\"   displayName (выводимое имя)\"    givenName (имя)\"   su (фамилия)\"   sAMAccountName (УЗ)\"   principalName\"   "
           "distinguishedName (DN)\"   email\"   memberOf (в каких Группах )\"   whenCreated (время создания УЗ)\"   срок действия УЗ (Дата увольнения)")
    data_to_be_shown = ['search_bar', 'displayName', 'givenName', 'sn', 'sAMAccountName', 'userPrincipalName', 'distinguishedName', 'mail',
                        'memberOf', 'whenCreated', 'accountExpires']   # список данных по УЗ, которые показать
    out_table_format_excel (header, finded_users_info, data_to_be_shown)

    # вывод КОРОТКО инфо по имени, УЗ и Группе NCC...
    print ("\n" * 2 + "=" * 34 + "\nНайденная инфо КОРОТКО:\n\t\t(лучше скопировать таблицу ниже в Notepad++)\n")
    print ("\t   Строка поиска\t\t   displayName (выводимое имя)\t    sAMAccountName (УЗ)  memberOf (в каких Группах NCC....)")
    for i, user in enumerate(finded_users_info, 1):
        if user['memberOf']: user['memberOf'] = memberOf_from_AD_only_NCC(user['memberOf'])
        print(u"\t" + str(i) + u"\t" + str(user['search_bar']) + (3 + (21 - len(str(user['search_bar']).decode()))) * " "
              + str(user['displayName']) + (3 + (30 - len(str(user['displayName']).decode()))) * " "
              + ("   " if len(str(user['displayName']).decode()) > 30 else "")
              + str(user['sAMAccountName']) + (3 + (18 - len(str(user['sAMAccountName']).decode()))) * " "
              + ("   " if len(str(user['sAMAccountName']).decode()) > 18 else "")
              + str(user['memberOf']))

def searchUsers_byAccount_in_AD():
    action_message = ("--- Получение данных по УЗ из AD\n"
                        "--- Введите по одному логину в каждой новой строке.\n"
                        "\tОтправка пустой строки сигнализирует об окончании ввода.\n"
                        "\tПример строки - its.primer\n")
    list_accounts = enter_data_list(action_message, True)
    print "\t...в процессе - ждите ..."
    finded_users_info = []
    for i, account_AD in enumerate(list_accounts, 1):
        search_attributes = [
            u'displayName',  # Выводимое имя
            u'givenName',  # имя
            u'sn',  # (surname) фамилия
            u'sAMAccountName',  # УЗ пользователя
            u'userPrincipalName',  # Principal name
            u'distinguishedName',  # (DN) уникальный путь к объекту в иерархии каталога Active Directory
            u'mail',  # email
            u'memberOf',  # в каких Группах
            u'accountExpires',  # Срок действия учетной записи
            u'whenCreated',  # Дата создания
        ]
        search_filter = u"""
                    (&
                        (sAMAccountName={name})									   
                    )
                    """.format(name=account_AD)
        LDAPConn_entries = search_in_AD(search_filter, search_attributes)  # запуск поиска в AD
        results = analysis_info_from_AD(LDAPConn_entries)  # анализ результатов поиска в AD
        if results:
            finded_users_info += results  # в list с именем finded_users_info сохраняются найденные и преобразоавнные данные
        else:
            print  "по логину {} данные в AD не найдены".format(account_AD)

    # вывод на экран найденной инфо в формате для Excel
    header = ("\n" * 2 + "=" * 34 + "\nНайденная инфо:\n\t\t(лучше скопировать таблицу ниже в Excel,\n\t\t но предварительно поменять \" на \\t в notepad1++ или при чтении в Exccel)\n\n\"\"   sAMAccountName (УЗ)\"   "
                                  "displayName (выводимое имя)\"   givenName (имя)\"   sn (фамилия)\"   principalName\"   distinguishedName (DN)\"   email\"   "
                                  "memberOf (в каких Группах )\"   whenCreated (время создания УЗ)\"   срок действия УЗ (Дата увольнения)")
    data_to_be_shown = ['sAMAccountName', 'displayName', 'givenName', 'sn', 'userPrincipalName', 'distinguishedName',
                        'mail',
                        'memberOf', 'whenCreated', 'accountExpires']  # список данных по УЗ, которые показать
    if finded_users_info:
        out_table_format_excel(header, finded_users_info, data_to_be_shown)
    else:
        print "данные в AD не найдены"

    # вывод КОРОТКО инфо по имени, УЗ и Группе NCC...
    print ("\n" * 2 + "=" * 34 + "\nНайденная инфо КОРОТКО:\n\t\t(лучше скопировать таблицу ниже в Notepad++)\n")
    print ("\t   displayName (выводимое имя)\t\t   sAMAccountName (УЗ)\t   memberOf (в каких Группах NCC....)")
    sorted_finded_users_info  = sorted(finded_users_info, key=lambda x: x["displayName"])   # сортировка данных по полы displayName по алфавиту
    for i, user in enumerate(sorted_finded_users_info, 1):         # вывод данных
        if user['memberOf']: user['memberOf'] = memberOf_from_AD_only_NCC(user['memberOf'])   # в поле memberOf оставляем только группы NCC...
        print(u"\t" + str(i) + u"\t"
              + str(user['displayName']) + (3 + (30 - len(str(user['displayName']).decode()))) * " "
              + ("   " if len(str(user['displayName']).decode()) > 30 else "")
              + str(user['sAMAccountName']) + (3 + (21 - len(str(user['sAMAccountName']).decode()))) * " "
              + ("   " if len(str(user['sAMAccountName']).decode()) > 21 else "")
              + str(user['memberOf']))


# поиск в AD уволенных Users по имени/фамилии и дате увольнения
def AD_searchFiredUsers_byNameAndDateDismissal():
    """
         !!! Иметь в виду: в AD дата увольнения появляется уже после увольнения !!!

      Ищет уволенных Users в AD
        по тому, что прописано (содержится) в поле displayName (выводимое имя) (имя, фамилия, отчество, или их часть, - по указаннному сочетанию символов, что прописаны).
        + по дате увольнения (+- 3 дня) (рассматривается поле Срок действия учетной записи Истекает ... )
    _____________________________________________________________________________________________________________________________________________________"""
    clear()
    print(u"="*99 + u"Поиск пользователей в AD по имени и дате увольнения"
                    u"\n\tИщет уволенных Users в AD по тому, что прописано (содержится) в поле displayName (выводимое имя) "
                    u"\n\t\t\t(имя, фамилия, отчество, - по сочетанию символов, прописанному в поле)"
                    u"\n\t + по дате увольнения (+- 3 дня) (рассматривается поле Срок действия учетной записи Истекает ... )"
                    u"\n\t\tПо найденному выдает данные:"
                    u"\n\t\t\t- Выводимым именем"
                    u"\n\t\t\t- givenName (имя)"
                    u"\n\t\t\t- surname (фамилия)"
                    u"\n\t\t\t- Именем пользователя (УЗ) (sAMAccountName)"
                    u"\n\t\t\t- Principal Name"
                    u"\n\t\t\t- distinguishedName (DN)"
                    u"\n\t\t\t- email"
                    u"\n\t\t\t- memberOf (член групп)"
                    u"\n\t\t\t- whenCreated (время создания УЗ)"
                    u"\n\t\t\t- Срок действия учетной записи (в формате ДД.ММ.ГГГГ)" 
                    u"\n\n\t\t--- !!! Иметь в виду: в AD дата увольнения появляется уже после увольнения !!! ---\n\n" + "-"*99 + "\n")

    # Запрос имени пользователя
    action_message = u"Введите имя пользователя для поиска: "
    name = enter_string (action_message)

    # Запрос даты увольнения
    action_message = u"\n\tИнформация о формате даты:\n\t\t- Используйте ДД.ММ.ГГГГ (например: 19.06.2026)\n\t\t- Или ДД/ММ/ГГГГ (например: 19/06/2026)\nВведите дату увольнения: "
    date_dismissal = enter_data(action_message)

    print(u"\nИщем пользователей с именем '{}' и датой увольнения {}.").format(name, date_dismissal.strftime('%d.%m.%Y'))
    print(u"\t(интервал поиска: \u00B1 3 дня от указанной даты увольнения)")

    # Поиск пользователей и вывод данных
    try:
        users = search_users_in_AD_byName_and_maybeDates(name, date_dismissal)
        print(u"\n------- По заданной Строке поиска '" + str(name) + "' в AD найдено: {} записей".format(len(users)))
        if users:
            for i, user in enumerate(users, 1):
                print("\t" + str(i) + u" -------------------------------------------------")
                print(u"\t\tВыводимое имя: {}".format(user['displayName']))
                print(u"\t\tgivenName (имя): {}".format(user['givenName']))
                print(u"\t\tsurname (фамилия): {}".format(user['sn']))
                print(u"\t\tИмя пользователя (УЗ): {}".format(user['sAMAccountName']))
                print(u"\t\tPrincipal Name: {}".format(user['userPrincipalName']))
                print(u"\t\tdistinguishedName (DN): {}".format(user['distinguishedName']))
                print(u"\t\temail: {}".format(user['mail']))
                print(u"\t\tmemberOf (член групп): {}".format(user['memberOf']))
                print(u"\t\twhenCreated (время создания УЗ): {}".format(user['whenCreated']))
                print(u"\t\tСрок действия учетной записи (Дата увольнения): {}".format(user['accountExpires']))
    except Exception as e:
        print(u"Ошибка в модуле # поиск в AD уволенных Users по имени/фамилии и дате увольнения (AD_searchFiredUsers_byNameAndDateDismissal(): {}".format(str(e)))
    return


# запрос данных в БД
def read_data_DB(SQLRequest):
    try:
        conn = psycopg2.connect(conn_string)
        curcor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        curcor.execute(SQLRequest)
        result = curcor.fetchall()
        return result
    except Exception as e:
        print "Error in read_data_DB", str(sys.exc_info())
    finally:
        curcor.close()
        conn.close()


# Преобразует строку даты в формат datetime Принимает: ДД.ММ.ГГГГ или ДД/ММ/ГГГГ
def parse_date(date_str):
    # Попытка формата ДД.ММ.ГГГГ
    try:
        return datetime.strptime(date_str, '%d.%m.%Y')
    except ValueError:
        pass

    # Попытка формата ДД/ММ/ГГГГ
    try:
        return datetime.strptime(date_str, '%d/%m/%Y')
    except ValueError:
        pass

    raise ValueError(u"Неверный формат даты. Используйте ДД.ММ.ГГГГ или ДД/ММ/ГГГГ")


# Преобразует  объект datetime в Windows FileTime (целое число).
def datetime_to_filetime(dt_obj):
    """
    Преобразует объект datetime в Windows FileTime (целое число).
    accountExpires хранится как количество 100-наносекундных интервалов с 1601-01-01.
    """
    # Эпоха Windows
    epoch = datetime(1601, 1, 1)
    delta = dt_obj - epoch
    # Переводим секунды в 100-наносекундные интервалы
    filetime = int(delta.total_seconds() * 10000000)
    return filetime


# из всех Групп где прописана УЗ оставить только Группы NCC_....
def memberOf_from_AD_only_NCC (memberOf):
    memberOf_NCC = []
    for account_data_memberOf in memberOf:
        if (account_data_memberOf.startswith("NCC_", 3, 7)):
            memberOf_NCC.append(account_data_memberOf)
    return memberOf_NCC


# пауза - ожидание нажатия ENTER
def press_enter():
    raw_input("Для повтора нажмите клавишу ENTER...")



if __name__ == "__main__":
    more_info =  False                      # деактивировать показ информации при выполнении
    if len(sys.argv) > 1:
        if sys.argv[1] == "-moreInfo": more_info = True     # активировать показ информации при выполнении (если запущено с атрибутом -moreInfo
    main()
    print "\n\n"
    exit(0)
