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

    Разбор возмоностей работы cо списком  issues Jira
    
    Работает со списком issues, прочитаных из Jira по указанным параметрам



      Команды без 'print' скорее всего вносят изменение в Issue Jira


_____________________________________________________________________________________________________________________________________________________"""

"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""


  #------------------ логирование -----------------

  # Logging initializing
log_file = './Jira_Issuea.log'
  #logging.basicConfig()
logger = logging.getLogger("Jira_Issuea_Pythin2.7")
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
loginJira = "s.belyakov"
passJira = "свойПароль"

    # определение запроса в Jira - определение типа заявок, которые необходимо найти
      # тут все статусы. Все "Блокировка внутреннего номера", назначенное нашей группе.
# jql = 'status in ("ПРИОСТАНОВЛЕНА", "Зарегистрирована", "В работе", "Ждем ответа от клиента", "Отложено", "В очереди", "Первичная обработка", "Первичная обработка. 3 линия", "В очереди. 3 линия", "В работе. 3 линия", "Ждем согласования. 3 линия", "Ждем согласования") AND summary ~ "Блокировка внутреннего номера" AND ("Ответственная команда" in ("L3_Группа инженеров телефонии (TZ-21912)", "L3_Группа инженеров телефонии доступы (TZ-23896)") OR component = "Поддержка КСПД")  order by Rank ASC'    # тут все статусы. Дальше пробуем только  определенные
    # только заявки по которым требуется работа (т.е. "Блокировка внутреннего номера" без "Приостановлено" и т.п.)
# jql = ('status in ("Зарегистрирована", "В работе", "В очереди", "Первичная обработка", "Первичная обработка. 3 линия", "В очереди. 3 линия", "В работе. 3 линия") AND summary ~ "Блокировка внутреннего номера" AND ("Ответственная команда" in ("L3_Группа инженеров телефонии (TZ-21912)", "L3_Группа инженеров телефонии доступы (TZ-23896)") OR component = "Поддержка КСПД")  order by Rank ASC')   # только заявки по которым требуется работа
    # только мои заявки по которым требуется работа (т.е. "Блокировка внутреннего номера" без "Приостановлено" и т.п.)
# jql = ('project in ("SD") AND assignee = "s.belyakov" AND status in ("Зарегистрирована", "В работе", "В очереди", "Первичная обработка", "Первичная обработка. 3 линия", "В очереди. 3 линия", "В работе. 3 линия") AND summary ~ "Блокировка внутреннего номера" AND ("Ответственная команда" in ("L3_Группа инженеров телефонии (TZ-21912)", "L3_Группа инженеров телефонии доступы (TZ-23896)") OR component = "Поддержка КСПД")  order by Rank ASC')   # только заявки по которым требуется работа
jql = ('project in ("ACCESS") AND assignee = "s.belyakov" AND status in ("Зарегистрирована", "В работе", "В очереди", "Первичная обработка", "Первичная обработка. 3 линия", "В очереди. 3 линия", "В работе. 3 линия") AND summary ~ "Блокировка внутреннего номера" AND ("Ответственная команда" in ("L3_Группа инженеров телефонии (TZ-21912)", "L3_Группа инженеров телефонии доступы (TZ-23896)") OR component = "Поддержка КСПД")  order by Rank ASC')   # только заявки по которым требуется работа



  # ------------------ общие Settings -----------------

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


"""
  КОНЕЦ 
    здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""















print "_____________________________________________________________________________________________________________________________________________________"
print "Поиск задач в Jira  запущен "
print datetime.now()
print "_____________________________________________________________________________________________________________________________________________________\n\n\n"

logger.info ("\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\t_____________________________________________________________________________________________________________________________________________________\n\tПоиск задач в Jira  запущен \n\t_________________________________________________________________________________________________________________________________________________\n\n\n")











"""
  Получение из Jira данных по заявкам об уволенных пользователях
_____________________________________________________________________________________________________________________________________________________"""



print "\nЗапусквется поиск в Jira\n_____________________________________________________________________________________________________________________________________________________\n\n"
logger.info ("\nЗапусквется поиск в Jira\n_____________________________________________________________________________________________________________________________________________________\n\n")



  # подключение к Jira
jira = JIRA(options=jira_options, basic_auth=(loginJira, passJira))
print "\t------------ enter Jira"
logger.info("\t------------ enter Jira")





    # запрос в Jira с поиском заявок указанного в jql типа
issues_list = jira.search_issues(jql)

print "\n\t------------список заявок", issues_list, "\n\t------------\n\n"
logger.info ("\nсписок заявок" + str(issues_list) + "\n")



    # рассмотрение найденных заякок

for findedNameIssue in issues_list:
  print "\n\t-----------------------------------\n\tномер заявки " + str(findedNameIssue) # выводит на экран номер заявки
  logger.info ("\n\t-----------------------------------\n\tномер заявки " + str(findedNameIssue)) # выводид и лог-файл номер заявки
  # print "\t\t\t jira.issue(findedNameIssue).fields.issuelinks = " + str(jira.issue(findedNameIssue).fields.issuelinks)
  # print "\t\t\t jira.issue(findedNameIssue).fields.description = " + str(jira.issue(findedNameIssue).fields.description)
  # # print "\t\t\t jira.issue(findedNameIssue).fields.comment = " + str(jira.issue(findedNameIssue).fields.comment)
  # print "\t\t\t jira.issue(findedNameIssue).fields.project = " + str(jira.issue(findedNameIssue).fields.project)
  # # print "\t\t\t jira.issue(findedNameIssue).fields.worklog = " + str(jira.issue(findedNameIssue).fields.worklog)
  # print "\t\t\t jira.issue(findedNameIssue).fields.project.key = " + str(jira.issue(findedNameIssue).fields.project.key)
  # print "\t\t\t jira.issue(findedNameIssue).fields.issuetype.name = " + str(jira.issue(findedNameIssue).fields.issuetype.name)
  # print "\t\t\t jira.issue(findedNameIssue).fields.issuetype.name = " + str(dir(jira.issue(findedNameIssue).fields))
  # # print "\t\t\t jira.issue(findedNameIssue).fields.reporter.displayName = " + str(jira.issue(findedNameIssue).reporter)
  # print "\t\t\t jira.issue(findedNameIssue).fields.summary = " + str(jira.issue(findedNameIssue).summary)
  # print "\t\t\t jira.issue(findedNameIssue).fields.comment.comments = " + str(jira.issue(findedNameIssue).comment.comments)

  try:
      # разборк данных из завок
    # print "jira.issue(findedNameIssue) = " +str(jira.issue(findedNameIssue))
    # print "jira.issue(findedNameIssue).fields = " +str(jira.issue(findedNameIssue).fields)
    # print "jira.issue(findedNameIssue).fields.description = " +str(jira.issue(findedNameIssue).fields.description)
    # print "dir(jira.issue(findedNameIssue)) = " +str(dir(jira.issue(findedNameIssue).fields))






      # --------------------------------------------------------------
      # для определение как из Jira вытащить все требуеиые данные
      #        (оперделение в каком параметре искать)
      # --------------------------------------------------------------

    # notWork = ["__class__", "__delattr__"]
    # for dirsJiraIssue in dir(jira.issue(findedNameIssue)):
    #   print "\n___________________________________\n\t" + dirsJiraIssue
    #   # print "type = \t" + str(type(dirsJiraIssue))
    #   x = "print str(jira.issue(findedNameIssue)."+dirsJiraIssue + ")"
    #   print x + " = "
    #   exec(x)
    #   # x = "print str(dir(jira.issue(findedNameIssue).fields."+dirsJiraIssue + "))"
    #   # print x + " = "
    #   # exec(x)
    #   # if str(dirsJiraIssue)in notWork:
    #   #   print "skipped"
    #   #   continue
    #   print "\t-------"
    #   # print "\t\t\t" + str(jira.issue(findedNameIssue).fields.__class__)
    #

      # --------------------------------------------------------------
      # КОНЕЦ
      #     для определение как из Jira вытащить все требуеиые данные
      #        (оперделение в каком параметре искать)
      # --------------------------------------------------------------



        # --------------------------------------------------------------
        # рассмотр определенного парамета из issue Jira
        # --------------------------------------------------------------

      # рассмотр параметра __dict__
    print "\n___________________________________\n\t"
    parameters = jira.issue(findedNameIssue).__dict__
    print "type (parametr_dict) = ", type (parameters)
    # print "parametr_dict = \n\t\t\t", parameters

    # x = "print parametr_dict"
    # data_dict = {}
    # exec ("data_dict = " + x)

    print "parameters['raw']['fields']['summary'] =\n\t\t\t", parameters["raw"]["fields"]['summary']
    print "parameters['raw']['fields']['issuelinks'][0]['outwardIssue']['key'] =\n\t\t\t", parameters["raw"]["fields"]['issuelinks'][0]['outwardIssue']['key']
    print "parameters['raw']['fields']['issuelinks'][0]['outwardIssue']['fields']['summary'] =\n\t\t\t", parameters["raw"]["fields"]['issuelinks'][0]['outwardIssue']['fields']['summary']

    print "parameters['raw']['fields']['issuelinks'][0]['outwardIssue']['fields'] =\n\t\t\t", parameters["raw"]["fields"]['issuelinks'][0]['outwardIssue']['fields']
    print "-------------\nвывод группы параметров"
    for items_dict in parameters["raw"]['fields']['issuelinks'][0]['outwardIssue']['fields']:
      print items_dict
      exec ("print '\t\t\t', parameters['raw']['fields']['issuelinks'][0]['outwardIssue']['fields']['" + items_dict + "']")
      print "___"
    print "\t-------"



    # print "\t\t\t" + str(jira.issue(findedNameIssue).fields.__class__)

        # --------------------------------------------------------------
        # КОНЕЦ
        #     рассмотр определенного парамета из issue Jira
        # --------------------------------------------------------------



      # --------------------------------------------------------------
      #     разбор полученных str данных
      # --------------------------------------------------------------
    #   # print "\n^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n"
    # words_issues_descriptionText = issues_descriptionText.rsplit()
    # # print words_issues_descriptionText
    # # print "\n^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n"
    # for word in words_issues_descriptionText:
    #
    #   # print "word = ", word
    #
    #
    #
    #     # оперделение даты увольнения
    #   if word.endswith("Сообщаем"):
    #     indexWord = words_issues_descriptionText.index(word)
    #     # print "Определение даты - indexWord = ", indexWord
    #     if words_issues_descriptionText[indexWord+1] == "вам," and words_issues_descriptionText[indexWord+2] == "что":
    #       dataDismiss = words_issues_descriptionText[indexWord+3] + " " + month_nameToNumber(words_issues_descriptionText[indexWord+4]) + " " + words_issues_descriptionText[indexWord+5]
    #       dataDismiss = datetime.strptime(dataDismiss, '%d %m %Y').date()
    #
    #
    #     print "\t\t\b", dataDismiss, "\t",     # дата увольнения
    #
    #
    #
      #   # определение имени увольняющегося
      # if word == "увольняется":
      #   indexWord = words_issues_descriptionText.index(word)
      #   # print "определение имени - indexWord = ", indexWord
      #   nameDismiss = words_issues_descriptionText[indexWord+1]
      #   # print "шаг 1 nameDismiss = ", nameDismiss
      #   indexWord_next = indexWord + 2
      #   # print "words_issues_descriptionText[indexWord_next] при indexWord_next = ", indexWord_next, " получаем ", words_issues_descriptionText[indexWord_next]
      #   while words_issues_descriptionText[indexWord_next] != "занимающий":
      #     nameDismiss = nameDismiss + " " + words_issues_descriptionText[indexWord_next]
      #     indexWord_next += 1
      #     # print "words_issues_descriptionText[indexWord_next] при indexWord_next = ", indexWord_next, " получаем ", words_issues_descriptionText[indexWord_next]
      #   nameDismiss = nameDismiss.strip(",")
      #
      #   print "\b", nameDismiss.decode('UTF-8'.encode('cp866'), "\t"),   # Имя увольющегос
      #
      #
      #
      #   # оперделение УЗ увольняющегося
      # accountImoprtantInfo = "" # это следующий блок; но возможно уже здесь они будут заполняться
      # if word == "Учетная":
      #   indexWord = words_issues_descriptionText.index(word)
      #   # print "Определение аккаунта - indexWord = ", indexWord
      #   # print "words_issues_descriptionText[indexWord+1] = ", words_issues_descriptionText[indexWord+1]
      #   # print "words_issues_descriptionText[indexWord+2] = ", words_issues_descriptionText[indexWord+2]
      #   # print "words_issues_descriptionText[indexWord+3] = ", words_issues_descriptionText[indexWord+3]
      #   if words_issues_descriptionText[indexWord+1] == "запись" and words_issues_descriptionText[indexWord+2] == "сотрудника:":
      #     accountDismiss = words_issues_descriptionText[indexWord+3]
      #
      #     # если в Jira не указана УЗ сотрудника
      #   if accountDismiss =="" or accountDismiss == "Если":
      #     accountDismiss = "в заявке не указана УЗ! Смотреть вручную."
      #     print "\n\t\t\t\t !!!!!!!!! Jira - у пользователя не указано имя УЗ !!!!!!!!!!!"
      #   else:
      #     print "\b", accountDismiss, "\t"     # УЗ увольющегося
      #
      #
      #
      #
      #
      #   # оперделение не отменено ли увольнение
      # if word == "Добрый день! Увольнение отменено":
      #   accountImoprtantInfo += " | указано ОТМЕНА УВОЛЬНЕНИЯ "
      #   print "\b", accountImoprtantInfo, "\t"  # на УЗ ОТМЕНА УВОЛЬНЕНИЯ
      #
          # --------------------------------------------------------------
          # КОНЕЦ
          #     разбор полученных str данных
          # --------------------------------------------------------------


    #
    #  # сохранение полученных результатов
    # jira_data = [str(dataDismiss), str(nameDismiss), str(accountDismiss), str(accountImoprtantInfo)]
    # # print "\t\tjira_data = ", jira_data
    # results.update({str(findedNameIssue):jira_data})
    # # print "\t\tjira_result = ", results


    # logUserInfo (str(findedNameIssue), results[str(findedNameIssue)])



  except Exception as e:
    print '\n\t!!!!!!!!!!!!!!!!! Jira -  Возникла ошибка типа: ',  str(e)
    print '\n\tJira import - This is error: ', str(sys.exc_info())
    logger.error('\n\n\t\tError by Jira import: ' + str(sys.exc_info()))
    sys.exit()

#   finally:


  break  # остунока цикла перебора issue

#  # сорторивка словаря с issues по значениям issues
# results = collections.OrderedDict(sorted(results.items()))



jira.close()

print "\n---------------------------------------\n\tОбработка данных Jira завершена\n---------------------------------------\n\n\n"
logger.info ("\n---------------------------------------\n\tОбработка данных Jira завершена\n---------------------------------------\n\n\n")


"""
  КОНЕЦ
    Получение из Jira данных по заявкам об уволенных пользователях
_____________________________________________________________________________________________________________________________________________________"""







print "\n---------------------------------------\n\tРабота программы Jira_Issuea.py завершена\n---------------------------------------\n\n\n"
logger.info(
  "\n---------------------------------------\n\tРабота программы Jira_Issuea.pyзавершена\n---------------------------------------\n|\n|\n|\n|\n|\n|\n|\n\n\n\n\n\n\n\n\n\n\n")








