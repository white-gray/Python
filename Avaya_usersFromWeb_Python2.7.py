#  coding: utf-8

import base64
import sys
import requests
import logging
from logging.handlers import RotatingFileHandler
import collections
import xml.etree.ElementTree as ET



  # определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
  # _______________________________







"""
  Описание скрипта
  -----------------


С помощью этого скрипта можно получить данные по Users из файла Avaya_usersFromWEB.xml
  Сам .xml файл берется из IPO WebManagement при выборе Call Management -> Users, 
                                                                и там Actions -> Export All 
        Полученный файл надо переименовать в Avaya_usersFromWEB.xml, и поместить в папку с данным скриптом

  В этом файле более полная выгрузка по Users, чем посредством IPO API
    Но еще больше данных (НО НЕ ВСЕ!) в выгрузке Users из IPO manager
          
    В разделе  "### парсинг данных из файла from IPO WebManagement" указывается какие данные читаются
     Т.е. в программе надо прописать (дописать) какие данные требуются (т.к. читается только то, что запрашивается)
          
    В разделе "### вывод данны из файла from IPO WebManagement"   данные выводятся на экран (процессы); и конечные данные - в логфайл Avaya_usersFromWeb_Pythin2.7.log
          


Работает с любого компа где установлен Python 2.7

_____________________________________________________________________________________________________________________________________________________"""








"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""


  #################
  # set loggimg
  #################

  # Logging initializing
log_file = './Avaya_usersFromWeb_Pythin2.7.log'
logger = logging.getLogger(log_file)
logger.setLevel(logging.DEBUG)
handler = RotatingFileHandler(log_file, mode='w')
formatter = logging.Formatter()
handler.setFormatter(formatter)
logger.addHandler(handler)



   ##########################
   # используемые в программе
   ##########################


dataFromAvaya_FilefromWEB = {}


"""
  КОНЕЦ
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""















logger.info("\n\n\n\n\n\n\n\n\n------------------------------------ The program starts \n---------------------------------------")
print "\n---------------------------------------\n\tThe program starts\n---------------------------------------"

try:

        # ------------------------------------------------
        ### работа с файлом
        # ------------------------------------------------

    # чтение данных из файла Avaya_usersFromIPOmanager.xml для получения дополнительных данных (о forward & twinning)

  treeXML_fromWEBfile = ET.parse('Avaya_usersFromWEB.xml').getroot()

    # ________________________________ конец  чтение данных из файла Avaya_usersFromIPOmanager.xml'


        # ------------------------------------------------
        ### <---------- КОНЕЦ работа с файлом
        # ------------------------------------------------




        # ------------------------------------------------
        ###    парсинг полученных данных
        # _________________________________________________



        # ---------------------------------------------------
        ### парсинг данных из файла from IPO WebManagement
        # ---------------------------------------------------

  logger.info("--- получение данных из файла Avaya_usersFromWEB.xml  ___________________________________________\n\t")
  print ("--- получение данных из файла Avaya_usersFromWEB.xml   _____")

  extension_IPOmanager = "-zero-"
  fullName_IPOmanager = "-zero-"
  name_IPOmanager = "-zero-"
  DownloadRecordings_IPOmanager = "-zero-"


  for ws_object in treeXML_fromWEBfile[0]:
    for user in ws_object.findall('User'):
      # print "\n\n----------------\n\tUser = ", user, "\n\t\t User.text = ", user.text, "\n\t\t User.tag = ", user.tag, "\n\t\t User.attrib = ", user.attrib

        # определение Extension
      extension_WEB = user.find('Extension').text
      print "Extension = ", extension_WEB

        # определение Name
      name_WEB =  user.find('Name').text

        # определение FullName
      fullName_WEB  = user.find('FullName').text

      #   # определение DownloadRecordings
      # DownloadRecordings_WEB =  user.find('DownloadRecordings').text

      # Найти значение csm:AssignedPackage (поле Profile )
                              # значения:
                                  # 	1 Basic
                                  # 	2 Teleworker
                                  # 	3 Mobile
                                  # 	4 Power user
                                  # 	5 OfficeWorker
                                  # 	6 BranchUser
                                  # 	7 CentralizedUser
                                  #   8 NonLicensedUser
      assignedPackage_WEB =  user.find('AssignedPackage').text

        # Etag и Last-Modified - время последнего изменения состояния аппарата (подключение / отключение)
      etag_WEB = user.find('Etag').text
      lastModified_WEB = user.find('Last-Modified').text

        # ReplayOtherRecordings - список номеров, записи которых может прослушивать пользователь
      ReplayOtherRecordings_WEB = user.find('ReplayOtherRecordings').text


     # сохранение полученных результатов в словаре dataFromAvaya, где за ключ берется extension
    dataFromAvaya_FilefromWEB.update({extension_WEB:[extension_WEB, name_WEB, fullName_WEB, assignedPackage_WEB, etag_WEB, lastModified_WEB, ReplayOtherRecordings_WEB]})



     # запись данных в логфайл
    # logger.info ("\t" + dataFromAvaya_FilefromWEB[extension_WEB][0] + "\t" + dataFromAvaya_FilefromWEB[extension_WEB][1] + "\t" + dataFromAvaya_FilefromWEB[extension_WEB][2] + "\t" + dataFromAvaya_FilefromWEB[extension_WEB][3])



        # ---------------------------------------------------------
        ### КОНЕЦ парсинг данных из файла from IPO WebManagement
        # ---------------------------------------------------------




        # ------------------------------------------------
        ### вывод данны из файла from IPO WebManagement
        # ------------------------------------------------

  logger.info("\n\n___________________________________________\n Данные из файла from IPO WebManagement")
  print("\n\n___________________________________________\n Данные из файла from IPO WebManagement")
    # заголовок таблицы данных
  logger.info("Extension" + "\t" + "Name" + "\t" + "FullName" + "\t" + "assignedPackage_WEB" + "\t" + "Etag" + "\t" + "Last-Modified" + "\t" + "ReplayOtherRecordings")
  # print "dataFromAvayaWEB.keys()= ", dataFromAvayaWEB.keys()
  for ext in dataFromAvaya_FilefromWEB.keys():
    logger.info(str(dataFromAvaya_FilefromWEB[ext][0]) + "\t" + str(dataFromAvaya_FilefromWEB[ext][1]) \
                + "\t" + str(dataFromAvaya_FilefromWEB[ext][2]) + "\t" + str(dataFromAvaya_FilefromWEB[ext][3]) + "\t" \
                + str(dataFromAvaya_FilefromWEB[ext][4]) + "\t" + str(dataFromAvaya_FilefromWEB[ext][5]) + "\t" + str(dataFromAvaya_FilefromWEB[ext][6]))
    print "log из файла from IPO WebManagement OK for ext " + str(ext)

        # ------------------------------------------------
        ### КОНЕЦ вывод данны из файла from IPO WebManagement
        # ------------------------------------------------




except Exception as e:
  print '\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ', str(e)
  logger.info('\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ' + str(e))
  print '\n\tError by IPO import: ', str(sys.exc_info())
  logger.info('\n\tError by IPO import: ' + str(sys.exc_info()))
  sys.exit()



logger.info("\n------------------------------------ The program ends \n---------------------------------------\n\n\n\n\n")
print "\n---------------------------------------\n\tThe program ends\n---------------------------------------"
