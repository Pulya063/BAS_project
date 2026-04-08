Функция ПреобразоватьЗаказИзCRM(Payload) Экспорт

	// В реале тут лучше DTO, но на старте можно и так.
	Данные = Новый Структура;
	Данные.Вставить("ExternalOrderId", Payload.externalOrderId);
	Данные.Вставить("Version", Payload.version);
	Данные.Вставить("WarehouseCode", Payload.warehouseCode);
	Данные.Вставить("Channel", Payload.channel);
	Данные.Вставить("Status", Payload.status);
	Данные.Вставить("Customer", Payload.customer);
	Данные.Вставить("Items", Payload.items);
	Данные.Вставить("Payments", Payload.payments);
	Данные.Вставить("Comment", Payload.comment);

	Возврат Данные;

КонецФункции
