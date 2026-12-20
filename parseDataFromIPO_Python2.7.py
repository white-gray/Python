# coding=utf-8    #   НЕ УБИРАТЬ И НЕ МЕНЯТЬ! Работает с #  ! И это для Python2 где необходимо опредеоить кодировку


import base64
import sys
import requests
import logging

  # определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
  # _______________________________


"""
Описание:
    парсинг данных из файла userData_FromAvaya_response.content.data


    не забыть:
        найти <csm:DSSKeys />
        проверить что списки Ext и User совпадают


"""




"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""


   # Logging initializing
log_file = './parseDataFromIPO.log'
   #logging.basicConfig()
logger = logging.getLogger("parseDataFromIPO")
logger.setLevel(logging.DEBUG)
  # Set logging level @ params
maxBytes = 300000  # когда размер текущего лог-файла достигнет размера,  следующие записи будут попадать в другие файлы
backupCount = 1  # сколько всего будет сохраняться старых файлов логов (старые будут стираться) (+ рабочий файл)
handler = RotatingFileHandler(log_file, maxBytes=maxBytes, backupCount=backupCount, mode='a', encoding=None, delay=0)
# handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s %(levelname)s %(funcName)s line %(lineno)d:   %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

 # используемые в программе
dataFromAvaya = {}


"""
  КОНЕЦ
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""









"""
  здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""




 # Авторизация на IPO
def authorizationIPO():
  try:
    # линк для авторизации
    linkAuth ="https://IPserver:7070/WebManagement/ws/sdk/security/authenticate"

     # процесс авторизации
    global session
    session = requests.session()  # создаём сессию
    session.get(linkAuth, headers=headersAuth, timeout=(1, 3), verify=False)  # получаем cookie c токеном


  except Exception as e:
    print '\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ', str(e)
    print ('\n\tError by IPO import: ' + str(sys.exc_info()))
    sys.exit()

  finally:
    print "session.verify 1.1 = ", session.verify
    session.close()
    print "session.verify 1.2 = ", session.verify


 # GET запрос на IPO
def sessionGet(APIfunction):
  try:
    link = "https://IPserver:7070/WebManagement/ws/sdk/admin/v1/" + APIfunction
    return session.get(link, headers=headers, verify=False)

  except Exception as e:
    print '\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ', str(e)
    print ('\n\tError by IPO import: ' + str(sys.exc_info()))
    sys.exit()

  finally:
    print "session.verify 2.1 = ", session.verify
    session.close()
    print "session.verify 2.2 = ", session.verify

 # берет значение из строки "переменнная : значение"
def takeValue(searching):
  searching = searching.split(":")
  # print 'type(searching) = ', type(searching)
  # print 'type(searching[1]) = ', type(searching[1])
   # преобразование list в str
  # dataPosition = ""
  # for i in searching[1].split():
  #   dataPosition += i + " "
  # return dataPosition.strip()
  return searching[1].strip()

"""
  КОНЕЦ 
    здесь собраны все DEFs
_____________________________________________________________________________________________________________________________________________________"""





logger.info("\n\n\n\n\n\n\n\n\n------------------------------------ The program starts \n---------------------------------------")
print "\n---------------------------------------\n\tThe program starts\n---------------------------------------"


   # парсинг полученных данных
file = open(r'c:\tmp\Work\Python\userData_FromAvaya_response.content.data', 'r')





try:
    # берутся данные из файла. Реально надо рассмотреть готовую переменную с данными.
  textFromAvaya = file.read().rsplit('"User":')
  for dataUser in textFromAvaya:
    # logger.info("--- dataUser ___________________________________________"+ dataUser)

    words_dataUser = dataUser.rstrip().rsplit(",")
    # logger.info("--- words_dataUser ___________________________________________"+ str(words_dataUser))

    extension = "_extension_"
    fullName = "_fullName_"
    name = "_name_"

    for searching in words_dataUser:

       # определение Extension
      if searching.strip().startswith('"Extension": '):
        extension = takeValue(searching)
        print "Extension ", extension
       # определение FullName
      if searching.strip().startswith('"FullName": '):
        fullName = takeValue(searching)
        print "FullName ", fullName.strip()
       # определение Name
      if searching.strip().startswith('"Name": '):
        name = takeValue(searching)
        print "Name ", name

     # сохранение полученных результатов
    number_data = [extension, fullName, name]
    dataFromAvaya.update({extension:number_data})

    logger.info (dataFromAvaya[extension][0] + "\t" + dataFromAvaya[extension][1] + "\t" + dataFromAvaya[extension][2])



    # print extension
    # print number_data
    # for i in number_data:
    #   print i
    # print dataFromAvaya[extension]

    # logger.info (extension)
    # logger.info (fullName)
    # logger.info (name)
    # logger.info (dataFromAvaya[extension])
    # if dataFromAvaya[extension][0] == extension: print "!"
    # if dataFromAvaya[extension][1] == fullName: print "!!"
    # if dataFromAvaya[extension][2] == name: print "!!!"


except Exception as e:
  print '\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ', str(e)
  logger.info('\n\t!!!!!!!!!!!!!!!!! Возникла ошибка типа: ' + str(e))
  print ('\n\tError by file write: ', str(sys.exc_info()))
  logger.info('\n\tError by file write: ' + str(sys.exc_info()))
  sys.exit()
finally:
  file.close()




logger.info("\n------------------------------------ The program ends \n---------------------------------------\n\n\n\n\n")
print "\n---------------------------------------\n\tThe program ends\n---------------------------------------"
