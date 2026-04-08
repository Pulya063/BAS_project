Функция СинхронизироватьКлиента(CustomerDTO) Экспорт

	Клиент = DuplicateCustomerDetector.НайтиКлиента(CustomerDTO);
	Если Клиент <> Неопределено Тогда
		Возврат Клиент;
	КонецЕсли;

	НовыйКлиент = Новый Структура;
	НовыйКлиент.Вставить("ExternalId", CustomerDTO.ExternalId);
	НовыйКлиент.Вставить("FullName", CustomerDTO.FullName);
	НовыйКлиент.Вставить("Phone", CustomerDTO.Phone);
	НовыйКлиент.Вставить("Email", CustomerDTO.Email);

	Возврат НовыйКлиент;

КонецФункции
