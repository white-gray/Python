#!/usr/bin/python2
# -*- coding: utf-8 -*-

import sys
import logging
from logging.handlers import RotatingFileHandler
from ldap3 import Server, Connection, ALL

# дополнительное определение кодировки для Pythin 2
reload(sys)
sys.setdefaultencoding('utf8')



"""
  Описание скрипта
  -----------------
      Получение из LDAP (AD) данных по учеткам из списка
        Список учеток прописывается в файле AD_userData(fromList)_FromAD.lst
        
      
      Какие именно данные требуется предоставить на выходе, указывается в разделах:
                                                              #--------------------------
                                                              ### выборка требуемой инфо
                                                              #--------------------------
                                                          и                                                        
                                                              # -------------------------------------------
                                                              ###  вывод имеющихся данных по пользователям
                                                              # -------------------------------------------

        
  Результаты выводятся на экран и прописываются в файл "AD_userData(fromList)_FromAD_Python2.7.log"
    При каждом запуске скрипта лог-файл перезаписывается.
  
  Конечные данные выдаются в виде таблицы (в концн вывода).
      Для работы с ними лучше перенести их (copy-past) в MS Excel
  
  
  Работает с любого компа где установлен Python 2.7
_____________________________________________________________________________________________________________________________________________________"""




"""  настойки систем
_____________________________________________________________________________________________________________________________________________________"""

    # ------------------
    # AD
    # ------------------

ldaphost = 'host name ldaphostl'
ldaproot = 'dc=SD,dc=LOCAL'
ldapuser = 'cn=nccldap,ou=ncc,ou=service users,dc=sd,dc=local'
ldappass = 'password'

attributes = ['*']   # выводит все атрибуты каждой найденной записи в AD
# attributes = ['telephoneNumber', 'memberOf']  # выводить определенные атрибута

LDAPServer = Server(ldaphost, get_info=ALL)


    # ------------------
    # set loggimg
    # ------------------

log_file = './AD_userData(fromList)_FromAD_Python2.7.log'
logger = logging.getLogger(log_file)
logger.setLevel(logging.DEBUG)
handler = RotatingFileHandler(log_file, mode='w')
formatter = logging.Formatter()
handler.setFormatter(formatter)
logger.addHandler(handler)




    # --------------------------
    # используемые в программе
    # --------------------------


list_accounts_clean = []   # список аккаунтов AD по которым требуются данные
results = {}      #  конечные данные по рассмотренным учеткам
  # переменные описания состояния УЗ (входят в состав results )
account_AD = ""                               # имя УЗ пользователя
account_AD_domenName = ""                     # полное имя УЗ с доменом
account_data_info = ""                        # дополнительная информация по УЗ Пользователя
account_data_rip = ""                         # является ли пользователь уволенным (если пусто, - то нет; если "Аккаунт в папке R.I.P !" - значит уволен)
account_data_memberOf_memberOfList_NCC = []   # список NCC групп в AD в которых состоит пользователь (закладка Член групп)
account_data_telephoneNumber = ""             # содержимое поля: Общие -> Номер телефона


"""  КОНЕЦ
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""






"""  здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""

# запрос получения данный в LDAP (AD)
def toLDAP_search (ldaproot, ldapfilter, findingUserPrincipalName, attributes):
  LDAPConn.search(ldaproot, ldapfilter % findingUserPrincipalName, attributes=attributes)
  return LDAPConn.entries


""" выводит инфо на экран и в файл лога
      в качестве параметров ожидает:
               1. for_print_log - какую инфо вывести на экран и в лог
               2. loglevel - какой уровень лога указать в логе """
def print_logging (for_print_log, loglevel):
  print (for_print_log)
  exec ("logger." + loglevel + "(for_print_log)")


"""   КОНЕЦ
  здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""







print_logging("\n\n\n\n\n\n\n\n\n------------------------------------ The program starts \n---------------------------------------", "info")


# ----------------------------------------------------------------
###  чтение листа учеток пользователей, которых рассмотреть в AD
# ----------------------------------------------------------------

try:


      # чтение списки учеток из файла   --->
  file = open(r'.\AD_userData(fromList)_FromAD.lst ', 'r')
  print_logging("-----------------------read data from file", "info")
  try:
      list_accounts = file.read()
  except Exception as e:
    print_logging('\n\n\t!!!!!!!!! Ошибка при чтение списки учеток из файла: ' + str(sys.exc_info()), "error")
    sys.exit()
  finally:
    file.close()
      # <--- КОНЕЦ  чтение списки учеток из файла




       # парсинг полученных данных  --->

        # данные по удаляемым номерам
  list_accounts_dirty = list_accounts.strip().splitlines()
  print_logging("--- получено list_accounts_list ___________________________________________\n\t" + str(list_accounts_dirty) + "\n_______________________________________________\n", "info")
# print ("--- получено textForDelete _____")
  for data in list_accounts_dirty:
    print_logging("\t\tdata = " + data, "info")
     # пропускаем пустые строки, и строки комментария
    if data is None or len(str(data).strip()) == 0 or str(data).strip()[0] == "#":
      print_logging("\t\t\t эта строка не рассматривается\n\t\t\t---------------------", "info")
      continue
      # пропускаем если в файле строка прописана неверно (с пробелами)
    wrong_data = data.strip().find(" ")
    print_logging("wrong_data1 = " + str(wrong_data), "info")
    if wrong_data != -1:
      print_logging("\t\t\t в этой строке неверные данные\n\t\t\t---------------------", "info")
      continue
      # пропускаем если в файле строка прописана неверно (c более чем одной точкой)
    wrong_data = data.strip().split(".")
    print_logging("wrong_data2 = " + str(wrong_data), "info")
    if len(wrong_data) != 1 and len(wrong_data) != 2:
      print_logging("\t\t\t в этой строке неверные данные\n\t\t\t---------------------", "info")
      continue

    list_accounts_clean.append(data.strip())

      # <--- КОНЕЦ парсинг полученных данных  --->



except Exception as e:
  print_logging('\n\n\t!!!!!!!!! Ошибка при чтение листа учеток пользователей : ' + str(sys.exc_info()), "error")
  sys.exit()


        #-------------------------------------------------------------------
        ### КОНЕЦ
        ###     чтение листа учеток пользователей, которых рассмотреть в AD
        #-------------------------------------------------------------------






        # ---------------------------------------------------
        ###  получение данных из AD и выборка требуемой инфо
        # ---------------------------------------------------


try:

  print_logging("\n\n\t---------------------------------   поиск в AD -----------------------------------------", "info")


  print_logging("\n\n\tlist_accounts_clean = " + str(list_accounts_clean) + "\n-------------------------------------------------------------------------\n\n", "info")

      #-----------------
      ### поискт в AD
      # -----------------

  # LDAP initializing
  LDAPConn = Connection(LDAPServer, ldapuser, ldappass, auto_bind=True)
  # ad_group, ncc_group_id, ncc_profile, ncc_auth = ldapgroups[0]

  for account_AD in list_accounts_clean:
      # первоначально создается строка для данных по учетке
    account_AD_domenName = ""
    account_data_info = ""
    account_data_rip = ""
    account_data_memberOf_memberOfList_NCC = []
    account_data_telephoneNumber = ""
    account_data_title = ""
    results.update({account_AD: [account_AD_domenName, account_data_info, account_data_rip, account_data_memberOf_memberOfList_NCC, account_data_telephoneNumber, account_data_title]})

    print_logging("\tРассматриваем учетку: " + account_AD, "info")

    findingUserPrincipalName = account_AD + "@SD.LOCAL"
    print_logging ("\tfindingUserPrincipalName = " + findingUserPrincipalName, "info")
    ldapfilter = '(&(objectClass=person)(userPrincipalName=%s))'  # показывает данные по конкретному пользователю

      # поиск данных в AD
    LDAPConn_entries = toLDAP_search(ldaproot, ldapfilter, findingUserPrincipalName, attributes)

      # если пользователь не найден в AD, или найдена не одне запись
        # то пытаемся найти его другими способами
          # поиск УЗ в других (не @SD.LOCAL) доменах -------------->
    if len(LDAPConn_entries) == 0:
      print_logging("\t\tпо заданным значениям в AD в @SD.LOCAL не найдено записей. Пробуем поискать в других доменах", "info")
      nextDomen = ["@spbren.ru", "@samolet.ru", "@scor.ru"] # доманы, в которых ищется УЗ
      for nowDomen in nextDomen:
        print_logging("\t\t\tсмотрим в домене " + nowDomen, "info")
        findingUserPrincipalName = account_AD + nowDomen
        # print "\t\tfindingUserPrincipalName = ", findingUserPrincipalName
        LDAPConn_entries = toLDAP_search(ldaproot, ldapfilter, findingUserPrincipalName, attributes)
        if len(LDAPConn_entries) != 0:
          print_logging("\t\tнайдена УЗ " + findingUserPrincipalName + ", - будет рассмотрена она" , "info")
          break
          # <--------- конец поиск УЗ в других (не @SD.LOCAL) доменах

    if len(LDAPConn_entries) == 0:
      print_logging("\t\t\t\t----------- по заданным значениям в AD не найдено записей", "info")
      results[account_AD][1] += "по заданным значениям в AD не найдено записей. Требуется рассмотреть эту запись вручную"
      continue
    elif len(LDAPConn_entries) > 1:
      print_logging("\t\t\t\t----------- по заданным значениям в AD найдено сразу "+ str(len(LDAPConn_entries)) + " записей. Требуется рассмотреть эту запись вручную\n", "info")
      results[account_AD][1] += "по заданным значениям в AD найдено сразу "+ str(len(LDAPConn_entries)) + " записей. Требуется рассмотреть эту запись вручную"
      continue

    account_AD_domenName = findingUserPrincipalName

      #-----------------
      ### КОНЕЦ
      ###     поискт в AD
      # -----------------



      #--------------------------
      ### выборка требуемой инфо
      #--------------------------


    print_logging("\n\t--------- по " + str(account_AD) + " найдена информация:", "info")

    for userData_fromLDAP in LDAPConn_entries:
      print_logging ("\tuserData_fromLDAP = \n\t\t" + str(userData_fromLDAP) + "\n\t-------------------------------------------", "info")

      #   # уволился ли (прописан в R.I.P в атрибуте DN)
      # if str(userData_fromLDAP.entry_dn).find(',OU=R.I.P,') != -1: account_data_rip += "Аккаунт в папке R.I.P !"
      #
      #   # содержимое поля: Должность
      # try:
      #   account_data_title = str(userData_fromLDAP['title']) # должность пользователя
      # except:
      #   account_data_title = "должность не прописана в AD"

        # в каких Группах NCC_.... прописан
      account_data_memberOf_memberOfList_NCC = []
      try:
        for account_data_memberOf in userData_fromLDAP['memberOf']:
          if (account_data_memberOf.startswith("NCC_", 3, 7)):
            account_data_memberOf_memberOfList_NCC.append(account_data_memberOf)
      except:
        None

      #   # содержимое поля: Общие->Номер телефона
      # try:
      #   account_data_telephoneNumber = str(userData_fromLDAP['telephoneNumber']) # номер телефона пользователя
      # except:
      #   None
      # if len(account_data_telephoneNumber) == 0: account_data_telephoneNumber = ""

      results[account_AD] = [a + b for a, b in zip(results[account_AD], [account_AD_domenName, account_data_info, account_data_rip, account_data_memberOf_memberOfList_NCC, account_data_telephoneNumber, account_data_title])]
        # --------------------------
        ### КОНЕЦ
        ### выборка требуемой инфо
        # --------------------------





  print "\n---------------------------------------\n\tОбработка данных AD завершена\n---------------------------------------\n\n\n"

except Exception as e:
  print_logging('\n\n\t!!!!!!!!! Ошибка при разбор получение данных из AD и выборка требуемой инфо: ' + str(sys.exc_info()), "error")
  sys.exit()

        # --------------------------------------------------------
        ### КОНЕЦ
        ###     получение данных из AD и выборка требуемой инфо
        # --------------------------------------------------------





        # -------------------------------------------
        ###  вывод имеющихся данных по пользователям
        # -------------------------------------------

print_logging("\n\n-----------------------------------------------------------------------------------------------------", "info")
print_logging("УЗ\tДоменное имя\tДополнительная информация\tУвольнение\tСостоит в NCC группах\tСодерtжимое поля: Общие->Номер телефона\tДолжность", "info")

for account_AD in results.items():
  account_name = account_AD[0]
  account_AD_domenName,account_data_info, account_data_rip, account_data_memberOf_memberOfList_NCC, account_data_telephoneNumber, account_data_title = account_AD[1]
  print_logging(str(account_name) + "\t" + str(account_AD_domenName) + "\t" + str(account_data_info) + "\t" + str(account_data_rip) + "\t" + \
                str(account_data_memberOf_memberOfList_NCC) + "\t" + str(account_data_telephoneNumber) + "\t" + str(account_data_title), "info")


  # --------------------------------------------------------
        ### КОНЕЦ
        ###     вывод имеющихся данных по пользователям
        # --------------------------------------------------------


print_logging("\n------------------------------------ The program ends \n---------------------------------------\n\n\n\n\n", "info")
sys.exit()
