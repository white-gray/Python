# -*- coding: utf-8 -*-

from datetime import datetime, timedelta
import sys
import ldap3
from ldap3 import Server, Connection, SUBTREE, SAFE_SYNC
from ldap3.utils.conv import escape_filter_chars

# для изменения кодировки 1
import sys

# определение кодировки
reload(sys)
sys.setdefaultencoding('utf8')
# _______________________________




"""
  Описание скрипта
  -----------------
    
    !!! Иметь в виду: в AD дата увольнения появляется уже после увольнения !!!
    
  Ищет уволенных Users в AD 
    по тому, что прописано (содержится) в поле Выводимое имя (имя, фамилия, отчество (если оно там прописано), - по сочетанию символов, прописанному в поле).
    + по дате увольнения (+- 3 дня) (рассматривается поле Срок действия учетной записи Истекает ... )
        
        По найденному выдает данные:
            - Выводимым именем
            - given_name (имя)
            - surname (фамилия)
            - Именем пользователя (УЗ) (sAMAccountName)
            - Principal Name
            - distinguishedName (DN)
            - Email
            - whenCreated (время создания УЗ)
            - Срок действия учетной записи (в формате ДД.ММ.ГГГГ)


Работает с любого компа где установлен Python 2.7

_____________________________________________________________________________________________________________________________________________________"""





"""
  настойки систем
_____________________________________________________________________________________________________________________________________________________"""

 # ------------------ LDAP Settings -----------------
ldaphost = 'host name ldaphostl'
ldaproot = 'dc=SD,dc=LOCAL'
ldapuser = 'cn=nccldap,ou=ncc,ou=service users,dc=sd,dc=local'
ldappass = 'password'



  # ------------------ переменные проги -----------------



"""
  КОНЕЦ 
    настойки систем
_____________________________________________________________________________________________________________________________________________________"""





"""
    DEFs
_____________________________________________________________________________________________________________________________________________________"""


# Преобразует строку даты в формат datetime




# ввод одного значения
def enter_one_value(action_message):
    try:
        value = raw_input(action_message).strip()
        if value == "": return enter_one_value(action_message)  # запуск модуля заново, если ничего не ввели
        return value
    except Exception as e:
        print(u"Ошибка при вводе имени: {}".format(str(e)))
        sys.exit()



# ввод даты
def enter_data(action_message):
    try:
        date_str = enter_one_value(action_message)
        termination_date = parse_date(date_str)
        return termination_date
    except ValueError as e:
        print(u"Ошибка: {}".format(str(e)))
        return enter_data(action_message)    # запуск модуля заново, если ничего не ввели
    except Exception as e:
        print(u"Ошибка при вводе даты (enter_data(action_message): {}".format(str(e)))
        return enter_data(action_message)    # запуск модуля заново, если ничего не ввели





# Преобразует строку даты в формат datetime
    # Принимает: ДД.ММ.ГГГГ или ДД/ММ/ГГГГ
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


# Поиск пользователей в AD по имени (displayName) и дате увольнения (accountExpires) +- 3 дня
def find_users_in_ad(name, termination_date):
    """
    Args:
        name: имя для поиска (частичное совпадение по displayName)
        termination_date: дата увольнения (datetime)

    Returns:
        list: найденные пользователи
    """
    # Расчет интервала ±3 дня
    start_date = termination_date - timedelta(days=3)
    end_date = termination_date + timedelta(days=3)

    # Преобразуем даты в целые числа (FileTime) для фильтра LDAP
    # start_date -> начало дня
    # end_date -> конец дня (добавим 1 день, чтобы охватить весь последний день, или используем <=)
    # Для точности возьмем начало start_date и конец end_date

    # Корректируем время: start_date в 00:00:00, end_date в 23:59:59
    start_dt = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_dt = end_date.replace(hour=23, minute=59, second=59, microsecond=0)

    date_from_int = datetime_to_filetime(start_dt)
    date_to_int = datetime_to_filetime(end_dt)


    # поиск в AD
    try:
        # Создание сервера и подключение
        LDAPServer = Server(ldaphost, get_info=ldap3.ALL)
        LDAPConn = Connection(LDAPServer, ldapuser, ldappass, auto_bind=True)

        if not LDAPConn.bind():
            raise Exception(u"Ошибка подключения к AD: {}".format(LDAPConn.result))

        ''' Формирование фильтра поиска
            1. Частичное совпадение по displayName
            2. Фильтр по accountExpires (Срок действия) в целочисленном формате
            '''

        # Подготовка имени для фильтра
            # escape_filter_chars возвращает unicode, если вход unicode
        name = escape_filter_chars(name)

        # ВАЖНО: accountExpires сравнивается как целое число

        search_filter = u"""
        (&
            (displayName=*{name}*)
            (accountExpires>={date_from})
            (accountExpires<={date_to})
        )
        """.format(name=name, date_from=date_from_int, date_to=date_to_int)

        # атрибуты поиска пользователей
        search_attributes = [
            u'displayName',  # Выводимое имя
            u'givenName',          # имя
            u'sn',              # (surname) фамилия
            u'sAMAccountName',  # Имя пользователя
            u'userPrincipalName',  # Principal name
            u'distinguishedName',   # (DN) уникальный путь к объекту в иерархии каталога Active Directory
            u'accountExpires',  # Срок действия учетной записи
            u'whenCreated',  # Дата создания
            u'mail'  # Email
        ]


        LDAPConn.search(
            search_base=ldaproot,
            search_filter=search_filter,
            search_scope=SUBTREE,
            attributes=search_attributes
        )

        # Сбор результатов
        results = []
        if LDAPConn.entries:
            for entry in LDAPConn.entries:
                user_data = {}

                try:
                    user_data['display_name'] = entry.displayName
                    user_data['given_name'] = entry.givenName
                    user_data['surname'] = entry.sn
                    user_data['userPrincipalName'] = entry.userPrincipalName
                    user_data['sAMAccountName'] = entry.sAMAccountName
                    user_data['distinguishedName'] = entry.distinguishedName
                    user_data['mail'] = entry.mail
                    user_data['whenCreated'] = entry.whenCreated
                    if entry.accountExpires: user_data['accountExpiresFormatted'] = entry.accountExpires
                    else:
                        user_data['accountExpiresFormatted'] = 'Не указано'

                    results.append(user_data)

                except AttributeError as ae:
                    print u"Предупреждение: Атрибут не найден в записи: {}".format(str(ae))
                    continue

        else:
            print u"Ничего не найдено по запросу: {}".format(name)


        LDAPConn.unbind()
        return results

    except Exception as e:
        raise Exception(u"Ошибка в модуле # Поиск пользователей в AD по имени (displayName) и дате увольнения (accountExpires) +- 3 дня (find_users_in_ad(name, termination_date): {}".format(str(e)))





"""
  КОНЕЦ
    DEFs
_____________________________________________________________________________________________________________________________________________________"""





"""
    сама прога
_____________________________________________________________________________________________________________________________________________________"""

print(u"=================================================")
print(u"Скрипт поиска пользователей в AD по имени и дате увольнения")
print(u"=================================================\n")


# Запрос имени пользователя
action_message = u"Введите имя пользователя для поиска: "
name = enter_one_value (action_message)

# Запрос даты увольнения
action_message = u"\n\tИнформация о формате даты:\n\t\t- Используйте ДД.ММ.ГГГГ (например: 19.06.2026)\n\t\t- Или ДД/ММ/ГГГГ (например: 19/06/2026)\nВведите дату увольнения: "
date_dismissal = enter_data(action_message)

print(u"\nИщем пользователей с именем '{}' и датой увольнения {}.").format(name, date_dismissal.strftime('%d.%m.%Y'))
print(u"\t(интервал поиска: \u00B1 3 дня от указанной даты увольнения)")

# Поиск пользователей
try:
    users = find_users_in_ad(name, date_dismissal)

    print(u"\n\n=================================================")
    print(u"Найдено пользователей: {}".format(len(users)))
    print(u"=================================================")

    if users:
        for i, user in enumerate(users, 1):
            print("\t" + str(i) + u" -------------------------------------------------")
            print(u"\t\tВыводимое имя: {}".format(user['display_name']))
            print(u"\t\tgiven_name: {}".format(user['given_name']))
            print(u"\t\tsurname: {}".format(user['surname']))
            print(u"\t\tИмя пользователя (УЗ): {}".format(user['sAMAccountName']))
            print(u"\t\tPrincipal Name: {}".format(user['userPrincipalName']))
            print(u"\t\tdistinguishedName (DN): {}".format(user['distinguishedName']))
            print(u"\t\tEmail: {}".format(user['mail'] if user['mail'] else 'Не указан'))
            print(u"\t\twhenCreated (время создания УЗ): {}".format(user['whenCreated']))
            try:            # для обхода того, что в AD, бывает, указаны даты before 1900, или в поле вообще не дата (а другой тип), - что не понимает модуль datatime
                clean_date_str = str(user['accountExpiresFormatted']).split('+')[0]
                clean_date_str = str(clean_date_str).split('.')[0]
                print(u"\t\tСрок действия учетной записи (Дата увольнения): {}".format(datetime.strptime(clean_date_str, '%Y-%m-%d %H:%M:%S').strftime('%d.%m.%Y')))
            except Exception as e:
                print(u"Ошибка: {}".format(str(e)))
    else:
        print(u"Пользователи не найдены")

except Exception as e:
    print(u"Ошибка в основной программе: {}".format(str(e)))


"""
  КОНЕЦ
    сама прога
_____________________________________________________________________________________________________________________________________________________"""