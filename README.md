# Python for Avaya IPO Server Edition v11
написанное на Python для Avaya IPO Server Edition v11

*Данные с IPO читаются через API*

> *Более подробное описание действия и возможностей скриптов находятся в текстах самих скриптов*

## Avaya_change_users_fromList_Python2.7.py
* С помощью этого скрипта можно внести изменения в настройки Users на IPO


## Avaya_delete_users_fromList_Python2.7.py
* С помощью этого скрипта из IPO удаляются Users и соответствующие Exteisions из списка


## Avaya_extensions_searchEmptyPool_Python2.7.py
* С помощью этого скрипта можно найти пул свободных последовательных номеров требуемого раззмера в системе Avaya IP Office, или опеределить какие пулы Exteisions  еще свободны.
  > Помогает, когда, например, надо прописать несколько номеров для одного отдела, - чтобы у них были "близкие" номера.


## Avaya_read_extensionsData.py
* С помощью этого скрипта можно получить данные по Exteisions и их GUIDs из ситемы Avaya IP Office


## Avaya_read_usersData_fromAPIandWEB_Python2.7.py
* С помощью этого скрипта можно получить данные по Users, и их GUIDs, из сиситемы Avaya IP Office


## Avaya_usersFromIPOmanager_Python2.7.py
* С помощью этого скрипта можно получить данные IPO по Users из файла Avaya_usersFromIPOmanager.xml
  > Сам файл надо предварительно получить из Avaya IPO manager -> меню Tools -> Export -> User


## Avaya_usersFromWeb_Python2.7.py
* С помощью этого скрипта можно получить данные по Users из файла Avaya_usersFromWEB.xml
  > сам .xml файл берется из IPO WebManagement
