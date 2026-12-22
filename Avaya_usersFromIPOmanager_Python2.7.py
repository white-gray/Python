#  coding: utf-8

import base64
import sys
import requests
import logging
import collections
import xml.etree.ElementTree as ET
from logging.handlers import RotatingFileHandler


# определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
# _______________________________


"""
  Описание скрипта
  -----------------


С помощью этого скрипта можно получить данные IPO по Users из файла Avaya_usersFromIPOmanager.xml
  Сам файл надо предварительно получить из Avaya IPO manager -> меню Tools -> Export -> User

      Полученный из IPO manager файл надо переименовать в Avaya_usersFromIPOmanager.xml, и поместить в папку с данным скриптом

  В этом файле наиболее полная выгрузка Avaya IPO по Users и Extensions
    Но там нет:
        Etag                время последнего изменения состояния аппарата (подключение / отключение)
        Last-Modified       время последнего изменения состояния аппарата (подключение / отключение)


    В программе надо прописать (дописать) какие данные требуются (т.к. читается только то, что запрашивается)
        Это делается в разделе "# Поиск значений" в теле цикла for user in users_data:
        Предварительно надо понять названия требуемых значений, - они определяются по содержимому рассматриваемого файла Avaya_usersFromIPOmanager.xml и главы 4.4 Users доки Avaya_Management_API_IPO11_0.pdf

  Дополнительно при рассмотрении файла, будет отмечено если у User не прописан Extension
  
  В конце будет показано сколько Users найдено
  
  Собираются все указанные данные IPO по Users. 
    При выводе результата можно ставить фильтр (метка "# фильтр вывода данных". Там if ...."
        (а если фильтр не нужен, - обратить внимание и отключить его)
  
  
  Конечная информация выводится на экран и в log файле Avaya_usersFromIPOmanager_Python2.7.log
    Данный файл при каждом запуске скрипта ПЕРЕЗАПИСЫВАЕТCЯ


Работает с любого компа где установлен Python 2.7

_____________________________________________________________________________________________________________________________________________________"""



"""  настойки систем
_____________________________________________________________________________________________________________________________________________________"""

#################
# set loggimg
#################

log_file = './Avaya_usersFromIPOmanager_Python2.7.log'
logger = logging.getLogger(log_file)
logger.setLevel(logging.DEBUG)
handler = RotatingFileHandler(log_file, mode='w')
formatter = logging.Formatter()
handler.setFormatter(formatter)
logger.addHandler(handler)



##########################
# используемые в программе
##########################

dataFromAvaya_FileIPOmanaher = {}       # данные по users
counnt_users = 0                        # количество рассмотренных users

"""  КОНЕЦ
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""




logger.info(
    "\n\n\n\n\n\n\n\n\n------------------------------------ The program starts \n---------------------------------------")
print "\n---------------------------------------\n\tThe program starts\n---------------------------------------"

try:

        # ------------------------------------------------
        # чтение данных из файла
        # ------------------------------------------------

        # чтение данных из файла Avaya_usersFromIPOmanager.xml для получения дополнительных данных (о forward & twinning)
    namespace_tns = {'tns': 'http://xml.avaya.com/schema/import'}               # URL, прописанный в XML-файле - деление XML данных на рездалы
    namespace_csm = {'csm': 'http://xml.avaya.com/schema/import_csm_b5800'}     # URL, прописанный в XML-файле - деление XML данных на рездалы

    treeXML_fromIPOmanagerFile = ET.parse('Avaya_usersFromIPOmanager.xml').getroot()  # чтение данных из  XML файла

        # ------------------------------------------------
        # <---------- КОНЕЦ чтение данных из файла
        # ------------------------------------------------


        # ---------------------------------------------------
        # парсинг данных из файла from IPO manager
        # ---------------------------------------------------

    logger.info("--- получение данных из файла Avaya_usersFromWEB.xml  запускается....")
    print ("--- получение данных из файла Avaya_usersFromWEB.xml  запускается....")


    # чтение данных по user
    users_data = treeXML_fromIPOmanagerFile.findall('tns:user', namespace_tns)

    #################
    # Поиск значений
    #################

        #  их можно искать по полному пути './commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:Extension/csm:Id'
        #  а можно по короткому './/csm:Id'
            #  Но, как показала практика, - лучше по полному


    # расмматриваем значение в каждом разделе <tns:users>/<tns:user>
    for user in users_data:

        # в разделе /commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:Extension/

            # Найти значение csm:Id
        try:
            extension_Id = user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:Extension/csm:Id', namespace_csm).text
        except:
            extension_Id = "noExt"
            print ("\t\t no extension for user " + user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:Extension', namespace_csm).text)
            logger.info ("\t\t no extension for user " + user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:Extension', namespace_csm).text)


         # в разделе /commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/

            # Найти значение csm:Extension
        user_extension = user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:Extension', namespace_csm).text

            # Найти значение csm:Name
        user_name = user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:Name', namespace_csm).text

            # Найти значение csm:FullName
        user_FullName = user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:FullName', namespace_csm).text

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
        user_AssignedPackage = user.find('./commProfileSet/commProfileList/commProfile/csm:data/csm:ws_object/csm:User/csm:AssignedPackage', namespace_csm).text

            # сохранение полученных результатов в словаре dataFromAvaya, где за ключ берется user_name
            # если прописали новые значение, то надо их добавить и сюда
        dataFromAvaya_FileIPOmanaher.update({user_name: [extension_Id, user_extension, user_FullName, user_AssignedPackage]})

        counnt_users+= 1


    logger.info(".... получение данных из файла Avaya_usersFromWEB.xml  ОКончено")
    print (".... получение данных из файла Avaya_usersFromWEB.xml  ОКончено")



        # ---------------------------------------------------------
        # КОНЕЦ парсинг данных из файла from IPO manager
        # ---------------------------------------------------------

        # ------------------------------------------------
        # вывод данны из файла from IPO manager
        # ------------------------------------------------

    logger.info("\n\n___________________________________________\n\t\tДанные из файла from IPO manager")
    print("\n\n___________________________________________\n\t\tДанные из файла from IPO manager")

        # заголовок таблицы данных
        # если прописали новые значение, то надо их добавить и сюда
    logger.info("   Name" + "\t\t\t" + "  Ext_Id" + "  " + "Ext." +  "\t\t" + "FullName" + "\t\t\t\t" + "AssignedPackage")
    for name in dataFromAvaya_FileIPOmanaher.keys():
            # для ровного построения таблицы назначаем переменные с количеством проболев, которое зависит от длины (количества символов) предыдущего значения + 3 (расстояние между колонками)
            # если прописали новые значение, то надо их добавить и сюда
        spacas_name = (3+15-len(str(name).decode()))*" "
        spacas_Extension_Id = (3+5-len(str(dataFromAvaya_FileIPOmanaher[name][0]).decode()))*" "
        spacas_Extension = (3+4-len(str(dataFromAvaya_FileIPOmanaher[name][1]).decode()))*" "
        spacas_FullName = (3+31-len(str(dataFromAvaya_FileIPOmanaher[name][2]).decode()))*" "
        spacas_AssignedPackage = (3+1-len(str(dataFromAvaya_FileIPOmanaher[name][3]).decode()))*" "

            # фильтр вывода данных. Отключать при необзодимости.
        # if str(dataFromAvaya_FileIPOmanaher[name][3] == "4":

            # вывод собранных и указанных данных в лог файл
            # если прописали новые значение, то надо их добавить и сюда
        logger.info(str(name) + spacas_name + str(dataFromAvaya_FileIPOmanaher[name][0]) + spacas_Extension_Id \
                    + str(dataFromAvaya_FileIPOmanaher[name][1]) + spacas_Extension \
                    + str(dataFromAvaya_FileIPOmanaher[name][2]) + spacas_FullName + str(dataFromAvaya_FileIPOmanaher[name][3]))
        print "log из файла from IPO manager OK for name", name
    logger.info ("Всего собрано {count} позиций по пользователям".format(count=counnt_users))
    print "Всего собрано {count} позиций по пользователям".format(count=counnt_users)
        # ------------------------------------------------
        # КОНЕЦ вывод данны из файла from IPO manager
        # ------------------------------------------------




except Exception as e:
    print '\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ', str(e)
    logger.info('\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ' + str(e))
    print '\n\tError by IPO import: ', str(sys.exc_info())
    logger.info('\n\tError by IPO import: ' + str(sys.exc_info()))
    sys.exit()



logger.info("\n------------------------------------ The program ends \n---------------------------------------\n\n\n\n\n")
print "\n---------------------------------------\n\tThe program ends\n---------------------------------------"
