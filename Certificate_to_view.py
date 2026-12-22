# -*- coding: utf-8 -*-        # для отображения символов в корректной кодировке при исполнении черех CRON
# !/usr/bin/python2.7

""" если не стоят, - предварительно надо  поставить
                python2.7 -m pip install pyopenssl
               и
                python2.7 -m pip install cryptography==2.8
"""

from OpenSSL import crypto
import datetime
import os
import sys
# дополнительное определение кодировки для Pythin 2
reload(sys)
sys.setdefaultencoding('utf8')



""" Описапние:

        с помощью скрипта можно посмотреть сроки действия и другую инфо по файлу сертификата ( например .crt , .pem, .der )
            Надо указать полный путь к файлу сертификата; или, если файл расположен в той же папке, что и скрипт, то имя файла сертификата

Работает с любого компа где установлен Python 2.7
"""


# рассмотрение данных в файле и вывод результатов
def check_cert_expiration(cert_file_name):

    # Чтение сертификат из файла
    with open(cert_file_name, 'rb') as f:
        cert_readed_file = f.read()

    # решение бага формата PEM файла: после начального и до конечного маркеров, должны быть переносы строки (встречальсь, что их нет)
    print "data from file: \n" + cert_readed_file +"\n"
    if cert_readed_file.startswith("-----BEGIN CERTIFICATE-----") and cert_readed_file.find("\n") == -1:
        cert_readed_file = cert_readed_file[:27] + "\r\n" + cert_readed_file[27:]
        cert_readed_file = cert_readed_file[:-25] + "\r\n" + cert_readed_file[-25:]
        print "It was a bad format data from file!\n Now we are working with data: \n" + cert_readed_file + "\n"

        # Загружаем сертификат
    try:                                # формат PEM  (там текст начинается с "-----BEGIN CERTIFICATE-----". Файл *.crt тоже может быть в этом формате. )
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, cert_readed_file)
    except crypto.Error:                 # если это не PEM формат, пробуем формат бинарный (DER)
        print "Ошибка 1 : " + str(sys.exc_info())
        print "\t Данные в файле были рассмотрены в формате PEM  (там текст начинается с '-----BEGIN CERTIFICATE-----'. Файл *.crt тоже может быть в этом формате."
        try:                            # рассмотрение binary формата
            cert = crypto.load_certificate(crypto.FILETYPE_ASN1, cert_readed_file)
        except crypto.Error:
            print "Ошибка 2 : " + str(sys.exc_info())
            print "\t Данные в файле были рассмотрены и в binary формате"
            print "\n\tНе понятный формат данных в файле"
            sys.exit()

        #  Получение даты начала и окончания действия (в формате datetime)
    not_before_str = cert.get_notBefore().decode('utf-8')  # В Python 2.7 нужно декодировать
    not_after_str = cert.get_notAfter().decode('utf-8')  # В Python 2.7 нужно декодировать

        # 7 в datetime (формат: YYYYMMDDHHMMSSZ)
    not_before_str = datetime.datetime.strptime(not_before_str, "%Y%m%d%H%M%SZ")
    not_after_str = datetime.datetime.strptime(not_after_str, "%Y%m%d%H%M%SZ")

        # вывод данных по сертификату
    print"\n=== Информация о сертификате ==="
    print"\tИмя выдающего органа (Issuer):", cert.get_issuer().get_components()
    print"\tИмя владельца (Subject):", cert.get_subject().get_components()
    print"\tНачальный срок действия (Not Before):", not_before_str
    print"\tКонечный срок действия (Not After):", not_after_str
    print"\tНомер сертификата:", cert.get_serial_number()
    print"\tcert.pemАлгоритм подписи:", cert.get_signature_algorithm()

        # с этим не стал разбираться, т.к. сейчас это не надо ( это полный хэш сертификата и  первые 64 символа (256 бит) SHA-256 хэша сертификата — то есть первые 32 байта шестнадцатеричной строк )
    # try:
    #     print"SHA-1 хэш:", crypto.dump_certificate(crypto.FILETYPE_ASN1, cert).hex()
    # except:
    #     print "SHA-1 хэш на читается по причине: " + str(sys.exc_info())
    # try:
    #     print"SHA-256 хэш:", crypto.dump_certificate(crypto.FILETYPE_ASN1, cert).hex()[:64]
    # except:
    #     print "SHA-256 хэш на читается по причине: " + str(sys.exc_info())

        # Отдельно срок действия сертификата
    print("\nСрок действия сертификата: {}".format(not_after_str))

        # Сколько дней осталось (если не истёк)
    now = datetime.datetime.utcnow()
    diff = not_after_str - now
    days_left = diff.days
    print("Осталось дней: {}".format(days_left))

# запрос имени файла и определение что он существует
def enter_file_name():
    cert_file_name = raw_input('Введите имя файла сертификата (обычно .crt, .pem, или der) : ')
    if not os.path.exists(cert_file_name):
        print("Ошибка: файл не найден.")
        return enter_file_name()
    return cert_file_name

# Запуск программы
cert_file_name = enter_file_name()
check_cert_expiration(cert_file_name)