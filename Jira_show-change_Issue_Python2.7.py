# coding=utf-8    #   НЕ УБИРАТЬ И НЕ МЕНЯТЬ! Работает с #  ! И это для Python2 где необходимо опредеоить кодировку


import os.path
import os
import string
import codecs
import requests
import re
import json
import logging
from logging.handlers import RotatingFileHandler
import time
import collections
import ast
# import jira
from ldap3 import Server, Connection, ALL
from jira import JIRA
# import psycopg2
import xml.dom.minidom
import random
import requests
from datetime import datetime
# from Encryptioon_Decryption import Encryption_Decryption as ED



# для изменения кодировки 1
import sys
  # определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
  # _______________________________







"""
  Описание
    
    Разбор возможностей работы с Issues Jira (одна issue )
    
      Изначально надо указать с какой Issue работаем (ее KEY в значении  переменной changeIssueKey)
        Скрипт работает с одной определенной (указанной) Issue
        
      Команды без 'print' скорее всего вносят изменение в Issue Jira
  
  
_____________________________________________________________________________________________________________________________________________________"""









"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""


  #------------------ логирование -----------------

  # Logging initializing
log_file = './Jira_show-change_Issue.log'
  #logging.basicConfig()
logger = logging.getLogger("Jira_show-change_Issue_Pythin2.7")
logger.setLevel(logging.DEBUG)
  #Set logging level @ params
maxBytes = 300000         # когда размер текущего лог-файла достигнет размера,  следующие записи будут попадать в другие файлы
backupCount = 1  # сколько всего будет сохраняться старых файлов логов (старые будут стираться) (+ рабочий файл)
handler = RotatingFileHandler(log_file, maxBytes = maxBytes, backupCount = backupCount, mode='a', encoding=None, delay=0)
# handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s %(levelname)s %(funcName)s line %(lineno)d:   %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)



  # ------------------ Jira settings -----------------

    # задаем адрес Jira
jira_options = {'server': 'https://JiraServerName/'}
    # задаем пароль, логин
      # сейчас прописывается мои логин и пароль. Потом надо сделать общий системный
# accauntJira = ED('z4gio{bknt', 'mmgr&5BS8')
# loginJira = accauntJira.endLogin()    #  "зашифрованный логин"
# passJira = accauntJira.endPass()     #  "зашифрованный пароль"
  # или можно задать свой логин
loginJira = "techJiraForL3phoneGr"
passJira = "passwprd"


  # ------------------ общие Settings -----------------


changeIssueKey = "ACCESS-74552"
results={}  # там будут сохранены полученные данные из Jira


"""
  КОНЕЦ 
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""















"""
  здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""

  # перевод имени месяца в численное значение
def month_nameToNumber(monthName):
  months = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']
  monthNumber = months.index(monthName) + 1
  monthNumber = str(monthNumber)
  if len(monthNumber) < 2:
    monthNumber = "0" + monthNumber
  return monthNumber


  # запись логов по конкретной завке
def logUserInfo(nameIssue, issueResults):
  # print (str(nameIssue), "\t", str(issueResults[0]), "\t", str(issueResults[1]), "\t", str(issueResults[2]), "\t",         str(issueResults[3]), "\t", str(issueResults[4]), "\t", str(issueResults[5]), "\t", str(issueResults[6]))
  logger.info(str(nameIssue) + "\t" + str(issueResults[0]) + "\t" + str(issueResults[1]) + "\t" + str(issueResults[2]) + "\t" + str(issueResults[3]) + "\t" + str(issueResults[4]) + "\t" + str(issueResults[5]) + "\t" + str(issueResults[6]) + "\t" + str(issueResults[7]))



# --- недоделано вывод DICT
# def toSeeDict(dict, stage):
#   print "go"
#   print "type(dict) = ", type(dict)
#   for i in dict.items():
#     print "i = ", i
#     for q in range(stage):
#       print " ",
#     print  i[0]
#     if len(i) > 1 and i[1][0] == "{":
#       stage +=1
#       toSeeDict(i, stage)

"""
  КОНЕЦ 
    здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""















print "_____________________________________________________________________________________________________________________________________________________"
print "The programm starts "
print datetime.now()
print "_____________________________________________________________________________________________________________________________________________________\n\n\n"

logger.info ("\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\t_____________________________________________________________________________________________________________________________________________________\n\tThe programm  starts \n\t_________________________________________________________________________________________________________________________________________________\n\n\n")


"""
  Подучение инфо и внесение изменений в заявки Jira
_____________________________________________________________________________________________________________________________________________________"""



print "\nЗапусквется Внесение изменений в заявки Jira\n_____________________________________________________________________________________________________________________________________________________\n\n"
logger.info ("\nВнесение изменений в заявки Jira\n_____________________________________________________________________________________________________________________________________________________\n\n")


  # подключение к Jira
jira = JIRA(options=jira_options, basic_auth=(loginJira, passJira))
print "\t------------ enter Jira"
logger.info("\t------------ enter Jira")



try:


  print "changeIssueKey = ", changeIssueKey


      # запрос в Jira определенной issue
  changingIssue = jira.issue(changeIssueKey)

  print "\n\t------------рассматриваем ", changingIssue, "\n\t------------\n\n"
  logger.info ("\nрассматриваем " + str(changingIssue) + "\n")

  #   # комментарий
  # commentIssue = "отложено до 16:00 даты  увольнения"   # текст  комментария
  # # commentIssue = 'не найден телефонный номер, закрепленный за указанным пользователем.\nПо телефонии изменений не вносилось.'
  # # jira.add_comment(changingIssue, commentIssue)
  #
  #   # время работ по issue
  # executionTime = "9m"    # время работ по issue
  # # jira.add_worklog(changingIssue, timeSpent=executionTime)    # укаханиеt потреченного времени (executionTime)


  #   # перевод в статус "Решение" - "Решено"
  # jira.add_comment(changingIssue, commentIssue)  # оставляется коммент  (т.к. не срабатывает при transition_issue...)
  # jira.transition_issue(changingIssue, transition="31", worklog=executionTime, fields={'customfield_19626': {'id': '46800'}})  # меняется статус issue на "Решение" - "Решено" с укаханием потреченного времени (executionTime)
  #
  #   # перевод в статус "В ожидание" - "Дата оформления/увольнения"
  # jira.add_worklog(changingIssue, timeSpent=executionTime)    # укаханиеt потреченного времени (executionTime)
  # jira.transition_issue(changingIssue, transition="61", comment = commentIssue, fields={'customfield_19624': {'id': '45405'}, 'customfield_10400': '2025-04-16T15:31:00.000+0300'})  # меняется статус issue на "В ожидание" - "Дата оформления/увольнения" с укаханием комментария



  #   # перевод на другого Сотрудника в группе  "Назначить"
  # jira.add_comment(changingIssue, commentIssue)  # оставляется коммент  (т.к. не срабатывает при transition_issue...)
  # jira.transition_issue(changingIssue, transition="411", fields={'customfield_13517': {'name':'s.belyakov'}})





  # jira.add_worklog(changingIssue, timeSpent="16m")



    #------------------------------------------
    # рассмотрение статуса и состояния задач
    #__________________________________________

  #
  #   # рассмотр __dict___
  # print "\n---------------------------------------------------------------------------------------------------------------------------\n"
  # print "\tрассмотрение __dict__"
  # issueJira___dict__ = {}
  # print "type(jira.issue(changingIssue).__dict__) = ", type(jira.issue(changingIssue).__dict__)
  #
  # # exec ("issueJira___dict__ = " + jira.issue(changingIssue).__dict__)
  # issueJira___dict__ =  jira.issue(changingIssue).__dict__
  # print "type(issueJira___dict__) = ", type(issueJira___dict__)
  #
  # статус issue
  print "jira.issue(changingIssue).fields.status = ", jira.issue(changingIssue).fields.status
  #   # номер статуса issue
  # print "jira.issue(changingIssue).fields.status.id = ", jira.issue(changingIssue).fields.status.id
  #   # statusCategory issue
  # # print "jira.issue(changingIssue).fields.customfield_19624 = ", jira.issue(changingIssue).fields.customfield_19624
  # #   # statusCategory name issue
  # # print "jira.issue(changingIssue).fields.customfield_19624.id = ", jira.issue(changingIssue).fields.customfield_19624.id
  # #   # statusCategory id issue
  # # print "jira.issue(changingIssue).fields.customfield_19624.value = ", jira.issue(changingIssue).fields.customfield_19624.value
  #   # исполнитель issue
  # print "jira.issue(changingIssue).fields.assignee = ", jira.issue(changingIssue).fields.assignee
  #   # Коммиентарии issue
  print "jira.issue(changingIssue).fields.comment.comments = ", jira.issue(changingIssue).fields.comment.comments
  for id_comment in jira.issue(changingIssue).fields.comment.comments:
    print "id_comment = ", id_comment
    print "comment = ", id_comment.body





  print "comments of parent issue = ", jira.issue(changingIssue).__dict__["raw"]["fields"]['issuelinks'][0]['outwardIssue']['key']

    # Коммиентарии родительнской issue
  parentChangingIssue = jira.issue(changingIssue).__dict__["raw"]["fields"]['issuelinks'][0]['outwardIssue']['key']
  for id_parent_comment in jira.issue(parentChangingIssue).fields.comment.comments:        # проверка комментариев родительской issue из списка ее комментариев
    print "id_parent_comment = ", id_parent_comment
    print "parents comment = ", id_parent_comment.body



    # ____________________________________________
    # получение данных из текста issue
    # ___________________________________________

  # issues_descriptionText = jira.issue(changingIssue).fields.description
  #
  # words_issues_descriptionText = issues_descriptionText.rsplit()
  #
  # for word in words_issues_descriptionText:
  #
  #     # определение имени увольняющегося
  #   if word == "увольняется":
  #     indexWord = words_issues_descriptionText.index(word)
  #     print "\t\tзапущено определение имени - indexWord = ", indexWord
  #     nameDismiss = words_issues_descriptionText[indexWord + 1]
  #     print "\t\t\tшаг 1 nameDismiss = ", nameDismiss
  #     indexWord_next = indexWord + 2
  #     # print "words_issues_descriptionText[indexWord_next] при indexWord_next = ", indexWord_next, " получаем ", words_issues_descriptionText[indexWord_next]
  #     while words_issues_descriptionText[indexWord_next] != "занимающий":
  #       nameDismiss = nameDismiss + " " + words_issues_descriptionText[indexWord_next]
  #       indexWord_next += 1
  #       print "\t\t\t\twords_issues_descriptionText[indexWord_next] при indexWord_next = ", indexWord_next, " получаем ", \
  #       words_issues_descriptionText[indexWord_next]
  #     nameDismiss = nameDismiss.strip(",")
  #
  #     print "\t\t\t\t", nameDismiss, "\t"  # Имя увольющегос
  #
  #
  #     # оперделение УЗ увольняющегося
  #   # accountImoprtantInfo = "" # это следующий блок; но возможно уже здесь они будут заполняться
  #   if word == "Учетная":
  #     indexWord = words_issues_descriptionText.index(word)
  #     print "\t\tзапущено определение Учетки - indexWord = ", indexWord
  #     # print "Определение аккаунта - indexWord = ", indexWord
  #     # print "words_issues_descriptionText[indexWord+1] = ", words_issues_descriptionText[indexWord+1]
  #     # print "words_issues_descriptionText[indexWord+2] = ", words_issues_descriptionText[indexWord+2]
  #     # print "words_issues_descriptionText[indexWord+3] = ", words_issues_descriptionText[indexWord+3]
  #     if words_issues_descriptionText[indexWord + 1] == "запись" and words_issues_descriptionText[
  #       indexWord + 2] == "сотрудника:":
  #       accountDismiss = words_issues_descriptionText[indexWord + 3]

    # ____________________________________________
    # КОНЕЦ
    #   получение данных из текста issue
    # ___________________________________________

  #   # Отображение словаря по состоянию issue
  # # print "issueJira___dict__ = ", issueJira___dict__
  # logger.info ("issueJira___dict__ = \n" + str(issueJira___dict__))


  # toSeeDict(issueJira___dict__, 0)
  # for i1 in issueJira___dict__.items():
  #   print "\t----------\ni1 = ", i1, "\t type(i1) = ", type(i1)
    # i1 = ast.literal_eval(i1)
    # print "\t----------\ni1 = ", i1, "\t type(i1) = ", type(i1)

    # for i2 in i1:
    #   print "\n\t\t----------\ni2 = ", i2, "\t type(i2) = ", type(i2)
    #   for i3 in i2:
    #     print "\n\t\t\t----------\ni3 = ", i3, "\t type(i3) = ", type(i3)
    #     for i4 in i3:
    #       print "\n\t\t\t\t----------\ni4 = ", i4, "\t type(i4) = ", type(i4)
    #       for i5 in i4:
    #         print "\n\t\t\t\t\t----------\ni5 = ", i5, "\t type(i5) = ", type(i5)



      # конкретные параметры
  # print "jira.issue(changingIssue).fields = ", jira.issue(changingIssue).fields
  # print "dir(jira.issue(changingIssue)) = ", dir(jira.issue(changingIssue))
  # print "jira.issue(changingIssue).fields.status = ", jira.issue(changingIssue).fields.status
  # # print "jira.issue(changingIssue).fields.status.id ", jira.issue(changingIssue).fields.status.id
  # # print "jira.issue(changingIssue).__dict__ = ", jira.issue(changingIssue).__dict__
  # # print "jira.issue(changingIssue).__dict__['path']['key']['customfield_19624'] = ", jira.issue(changingIssue).__dict__['path']['key']['customfield_19624']
  #
  #   # показывает как задача попала в статус "В ожидании"
  #     # 45405 - отправлена изначально из ServiceDesk
  #     # 43407 - отправлена после просмотра в статус с пометкой "Решение технической проблемы"
  # print "jira.issue(changingIssue).__dict__['path']['key']['customfield_19624']['id'] = ", jira.issue(changingIssue).__dict__['raw']['fields']['customfield_19624']['id']
  #
  # # print "jira.issue(changingIssue).__dict__['raw'] = ", jira.issue(changingIssue).__dict__['raw']
  # # print "jira.issue(changingIssue).__dict__['id'] = ", jira.issue(changingIssue).__dict__['id']
  # print "jira.issue(changingIssue).fields.status.name ", jira.issue(changingIssue).fields.status.name
  # print "jira.issue(changingIssue).fields.status.description ", jira.issue(changingIssue).fields.status.description
  # print "jira.issue(changingIssue).fields.status.statusCategory ", jira.issue(changingIssue).fields.status.statusCategory
  # print "jira.issue(changingIssue).fields.status.statusCategory.id  ", jira.issue(changingIssue).fields.status.statusCategory.id
  # print "jira.issue(changingIssue).fields.status.statusCategory.name ", jira.issue(changingIssue).fields.status.statusCategory.name
  # print "dir jira.issue(changingIssue).fields.status ", dir(jira.issue(changingIssue).fields.status)
  # print "dir jira.issue(changingIssue).fields.status.id ", dir(jira.issue(changingIssue).fields.status.id)
  # print "dir jira.issue(changingIssue).fields.status.name ", dir(jira.issue(changingIssue).fields.status.name)
  # print "dir jira.issue(changingIssue).fields.status.statusCategory ", dir(jira.issue(changingIssue).fields.status.statusCategory)


  # print "------------------\nassigned  = ", jira.issue(changingIssue).fields.assignee
  # print "assigned_displayName  = ", jira.issue(changingIssue).fields.assignee.displayName
  # print "assigned_name  = ", jira.issue(changingIssue).fields.assignee.name
  #
  # print "------------------ все данные по зажаче - jira.issue(changingIssue).fields.__dict__\n\t = ", jira.issue(changingIssue).fields.__dict__







  #   # права пользователя (текущего)
  # print "\n---------------------------------------------------------------------------------------------------------------------------\n"
  # print "\tправа пользователя (текущего)"
  # my_permissions = jira.my_permissions()
  # print "my_permissions() = ", my_permissions
  # for i1 in my_permissions.values():
  #   print "\t----------\ni1 = ", i1
  #   for i2 in i1:
  #     print "\n\t\t----------\ni2 = ", i2
  #     for i3 in i2:
  #       print "\n\t\t\t----------\ni3 = ", i3
  #       for i4 in i3:
  #         print "\n\t\t\t\t----------\ni4 = ", i4
  #         for i5 in i4:
  #           print "\n\t\t\t\t\t----------\ni5 = ", i5





  #
  #   # показывает какие transition могкт быть у данной issue в ее ссстоянии
  #
  #     # далее разобрать с помощью скрипта Review DICT_Python.py
  # print "jira.transitions(changingIssue) = ", jira.transitions(changingIssue)
  #
  #     # или таклй вариант разбора
  # print "\n---------------------------------------------------------------------------------------------------------------------------"
  # print "\tкакие transition могкт быть у данной issue"
  # print "---------------------------------------------------------------------------------------------------------------------------\n"
  # transitions = jira.transitions(changingIssue)
  # for i in transitions:
  #   print i
  #   print ""
  #   print i['to']['statusCategory']['name']
  #   print i['to']['statusCategory']['id']
  #   print i['to']['description']
  #   print i['to']['id']
  #   print i['to']['name']
  #   print i['description']
  #   print i['id']
  #   print i['name']
  #   print "\nxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n"
  #
  #




except Exception as e:
  print '\n\t!!!!!!!!!!!!!!!!! Jira change issue -  Возникла ошибка типа: ',  str(e)
  print '\n\tJira change issue - This is error: ', str(sys.exc_info())
  logger.error('\n\n\t\tError by Jira change issue: ' + str(sys.exc_info()))
  sys.exit()

finally:
  jira.close()

#  # сорторивка словаря с issues по значениям issues
# results = collections.OrderedDict(sorted(results.items()))




print "\n---------------------------------------\n\tВнесение изменений в заявку Jira завершено\n---------------------------------------\n\n\n"
logger.info ("\n---------------------------------------\n\tВнесение изменений в заявку Jira завершено\n---------------------------------------\n\n\n")


"""
  КОНЕЦ
    Внесение изменений в заявки Jira
_____________________________________________________________________________________________________________________________________________________"""







print "\n---------------------------------------\n\tThe programm ended\n---------------------------------------\n\n\n"
logger.info(
  "\n---------------------------------------\n\tThe programm ended\n---------------------------------------\n|\n|\n|\n|\n|\n|\n|\n\n\n\n\n\n\n\n\n\n\n")








