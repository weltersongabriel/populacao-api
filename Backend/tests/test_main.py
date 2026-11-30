import unittest
from unittest.mock import patch

from main import health_detailed, lifespan
from services.cidade_service import CidadeService


class HealthDetailedTests(unittest.TestCase):
    def setUp(self):
        self.original_cache = CidadeService._municipios_cache
        self.original_cache_carregado = CidadeService._cache_carregado
        self.addCleanup(self._restore_cache)

    def _restore_cache(self):
        CidadeService._municipios_cache = self.original_cache
        CidadeService._cache_carregado = self.original_cache_carregado

    def test_reports_empty_cache_as_not_loaded(self):
        CidadeService._municipios_cache = []
        CidadeService._cache_carregado = False

        self.assertEqual(
            health_detailed(),
            {
                "status": "healthy",
                "cache": {
                    "status": "not_loaded",
                    "municipios_carregados": 0,
                },
            },
        )

    def test_reports_loaded_municipality_count(self):
        CidadeService._municipios_cache = [{"nome": "Salvador"}]
        CidadeService._cache_carregado = True

        self.assertEqual(
            health_detailed(),
            {
                "status": "healthy",
                "cache": {
                    "status": "loaded",
                    "municipios_carregados": 1,
                },
            },
        )


class LifespanTests(unittest.IsolatedAsyncioTestCase):
    async def test_preloads_municipalities_using_service_signature(self):
        with patch.object(
            CidadeService,
            "_carregar_municipios",
            return_value=[{"nome": "Salvador"}],
        ) as carregar:
            async with lifespan(None):
                pass

        carregar.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
