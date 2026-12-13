from autoservice.catalog import list_services, service_exists


def test_service_exists_known():
    for name in list_services():
        assert service_exists(name) is True


def test_service_exists_invalid():
    for name in (None, 42, [], {}, '', 'unknown', ' Диагностика'):
        assert service_exists(name) is False
