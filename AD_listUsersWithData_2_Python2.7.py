# -*- coding: utf-8 -*-

import sys
from ldap3 import Server, Connection, ALL, SUBTREE
import logging
from logging.handlers import RotatingFileHandler



# для изменения кодировки 1
import sys
  # определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
  # _______________________________


"""
  Описание скрипта
  -----------------


  Читает Users в AD , и выдает по ним все (или указанные) данные
        - если активировать раздел "# вывод всех данных полностью для каждого пользователя" - покажет полные данные по каждому User (с пометкой "entry = " )
        - если активировать раздел "# вывод всех указанных данных (если они есть) для каждого пользователя" - покажет только определенные в нем данные по каждому User
        - если никакой раздел не активен - данные не выводятся
           
  Обрабатывает все записи в AD
  
      в разделе "# показать число записей " (если активирован) можно указать сколько записей обработать (обычно используется при настройке)
  
    Конечная информация выводится на экран и в log файле AD_listUsersWithData_2_Pythin2.7.log
     Данный файл при каждом запуске скрипта ПЕРЕЗАПИСЫВАЕТCЯ

Работает с любого компа где установлен Python 2.7

_____________________________________________________________________________________________________________________________________________________"""






"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""


  #------------------ логирование -----------------

   # Logging initializing
log_file = './AD_listUsersWithData_2_Pythin2.7.log'
logger = logging.getLogger(log_file)
logger.setLevel(logging.DEBUG)
handler = RotatingFileHandler(log_file, mode='w')
formatter = logging.Formatter()
handler.setFormatter(formatter)
logger.addHandler(handler)




 # ------------------ LDAP Settings -----------------
ldaphost = 'host name ldaphostl'
ldaproot = 'dc=SD,dc=LOCAL'
ldapuser = 'cn=nccldap,ou=ncc,ou=service users,dc=sd,dc=local'
ldappass = 'password'
LDAPServer = Server(ldaphost, get_info=ALL)


      #------------------------------------------------
      # какие атрибуты показать
      #------------------------------------------------

# attributes = ['*']   # просматривает все атрибуты каждой найденной записи в AD
attributes = ['mailNickname', 'mail', 'proxyAddresses', 'msExchRecipientTypeDetails']  # выводить определенные атрибута



  # ------------------ переменные проги -----------------

here_msExchRecipientTypeDetails_1 = 0
here_msExchRecipientTypeDetails_8 = 0
errors = 0

"""
  КОНЕЦ 
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""










"""
    сама прога
_____________________________________________________________________________________________________________________________________________________"""


print "\nThe program starts\n_____________________________________________________________________________________________________________________________________________________\n\n"
logger.info("\n\n\n\n\n\n\n\n\n------------------------------------ The program starts \n---------------------------------------")



try:

    # LDAP initializing - Получение из LDAP данных по пользователям
  LDAPConn = Connection(LDAPServer, ldapuser, ldappass, auto_bind=True)
  entry_generator = LDAPConn.extend.standard.paged_search(ldaproot, '(&(objectClass=person))', search_scope = SUBTREE,  get_operational_attributes=True, paged_size = 1000, generator=True, attributes=attributes)
  print("LDAPConn.search  OK ")
  logger.info("LDAPConn.search  OK ")

  total_entries = 0
  for entry in entry_generator:
    total_entries += 1
    print "\n--------------------------------------------"
    logger.info("--------------------------------------------")

   x########################################################



    #   #########################################################
    #   # вывод всех данных полностью для каждого пользователя
    #   #########################################################
    #
    # print "entry = ", entry
    #
    #   #########################################################
    #   # КОНЕЦ
    #   #       вывод всех данных полностью для каждого пользователя
    #   #########################################################




      ########################################################################
      # вывод всех указанных данных (если они есть) для каждого пользователя
      ########################################################################

    try:
      print entry['dn']
      logger.info(entry['dn'])
      # print entry['attributes']["telephoneNumber"]
      # logger.info(entry['attributes']["telephoneNumber"])
    except Exception as e:
      None

    try:
      if entry['attributes']['msExchRecipientTypeDetails'] == 1:
        here_msExchRecipientTypeDetails_1 += 1
      elif entry['attributes']['msExchRecipientTypeDetails'] == 8:
        here_msExchRecipientTypeDetails_8 += 1
      else:
        print ("msExchRecipientTypeDetails = " + entry['attributes']['msExchRecipientTypeDetails'])
        print ("\tmail = " + entry['attributes']['mail'])
        print ("\tmailNickname = " +   entry['attributes']['mailNickname'])
        print ("\tproxyAddresses = " +   entry['attributes']['proxyAddresses']+ "\n")
    except Exception as e:
      errors +=1


      ########################################################################
      # КОЕЦ
      #       вывод всех указанных данных (если они есть) для каждого пользователя
      ########################################################################



  print('Total here_msExchRecipientTypeDetails_1:', here_msExchRecipientTypeDetails_1)
  print('Total here_msExchRecipientTypeDetails_8:', here_msExchRecipientTypeDetails_8)
  print('Total errors:', errors)



except Exception as e:
  print '\n\t!!!!!!!!!!!!!!!!!  find in LDAP - A type error occurred: ', str(e)
  print '\tError by find in LDAP: ' + str(sys.exc_info())
  sys.exit()

finally:
  if 'LDAPConn' in locals():
    LDAPConn.unbind()


"""
  КОНЕЦ
    сама прога
_____________________________________________________________________________________________________________________________________________________"""



logger.info("\n------------------------------------ The program ends \n---------------------------------------\n\n\n\n\n")
print "\n---------------------------------------\n\tThe program ends\n---------------------------------------"