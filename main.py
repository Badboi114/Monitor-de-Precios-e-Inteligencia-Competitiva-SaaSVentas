"""
Orquestador Principal - Monitor de Precios E-commerce España
Gestiona el flujo completo del sistema de monitoreo
"""

import argparse
import schedule
import time
from datetime import datetime
from loguru import logger
import yaml
import sys
import os

# Agregar path para imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.scraper import PriceScraper
from src.database import DatabaseManager
from src.comparador import PriceComparator
from src.alertas import AlertSystem


class PriceMonitor:
    """Orquestador principal del sistema"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Inicializa el monitor de precios
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        # Configurar logging
        logger.add(
            "logs/monitor_precios_{time:YYYY-MM-DD}.log",
            rotation="1 day",
            retention="30 days",
            level="INFO"
        )
        
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.scraper = PriceScraper(config_path)
        self.db = DatabaseManager(self.config['database']['path'])
        self.comparador = PriceComparator(config_path)
        self.alert_system = AlertSystem(config_path)
        
        logger.info("=" * 80)
        logger.info("🚀 Monitor de Precios E-commerce España - INICIADO")
        logger.info("=" * 80)
    
    def ejecutar_scraping(self):
        """Ejecuta el proceso de scraping de precios"""
        logger.info("📡 Iniciando scraping de precios...")
        
        try:
            # Obtener productos activos
            productos = self.db.get_productos_activos()
            
            if not productos:
                logger.warning("No hay productos activos para monitorear")
                return
            
            # Preparar datos para scraping
            # NOTA: En producción, las URLs vendrían de la base de datos
            productos_data = self._preparar_productos_scraping(productos)
            
            # Ejecutar scraping
            resultados = self.scraper.scrape_all_competitors(productos_data)
            
            # Guardar resultados en base de datos
            if resultados:
                self.db.save_multiple_precios(resultados)
                logger.info(f"✅ Scraping completado: {len(resultados)} precios guardados")
            else:
                logger.warning("⚠️  No se obtuvieron precios en el scraping")
            
        except Exception as e:
            logger.error(f"❌ Error en scraping: {e}")
    
    def _preparar_productos_scraping(self, productos) -> list:
        """Prepara la estructura de productos para scraping"""
        # En producción, esto vendría de una tabla de URLs en la BD
        # Por ahora, devolvemos estructura de ejemplo
        productos_data = []
        
        for producto in productos:
            # Aquí irían las URLs reales guardadas en la BD
            productos_data.append({
                'nombre': producto.nombre,
                'urls': {
                    # 'amazon': 'URL_REAL',
                    # 'elcorteingles': 'URL_REAL',
                    # 'mediamarkt': 'URL_REAL'
                }
            })
        
        return productos_data
    
    def ejecutar_comparacion(self):
        """Ejecuta el análisis de comparación de precios"""
        logger.info("🔍 Iniciando comparación de precios...")
        
        try:
            reporte = self.comparador.generar_reporte_competitividad()
            
            if 'error' not in reporte:
                logger.info(f"✅ Comparación completada")
                logger.info(f"   Índice de Competitividad: {reporte['resumen']['indice_competitividad']}%")
                logger.info(f"   Alertas Críticas: {reporte['alertas']['criticas']}")
                logger.info(f"   Alertas Advertencia: {reporte['alertas']['advertencias']}")
                
                return reporte
            else:
                logger.warning(f"⚠️  {reporte['error']}")
                
        except Exception as e:
            logger.error(f"❌ Error en comparación: {e}")
    
    def generar_reportes(self):
        """Genera reportes y exporta datos para Tableau"""
        logger.info("📊 Generando reportes...")
        
        try:
            # Reporte de texto
            reporte_texto = self.alert_system.generar_reporte_texto()
            
            # Guardar reporte
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            reporte_file = f"logs/reporte_alertas_{timestamp}.txt"
            with open(reporte_file, 'w', encoding='utf-8') as f:
                f.write(reporte_texto)
            
            logger.info(f"✅ Reporte guardado: {reporte_file}")
            
            # Exportar para Tableau
            if self.config['tableau']['export_csv']:
                archivos = self.alert_system.exportar_para_tableau(
                    self.config['tableau']['export_path']
                )
                logger.info(f"✅ Datos exportados para Tableau: {len(archivos)} archivos")
            
        except Exception as e:
            logger.error(f"❌ Error generando reportes: {e}")
    
    def ejecutar_ciclo_completo(self):
        """Ejecuta un ciclo completo: scraping + comparación + reportes"""
        logger.info("\n" + "=" * 80)
        logger.info(f"🔄 CICLO COMPLETO - {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        logger.info("=" * 80)
        
        # 1. Scraping
        self.ejecutar_scraping()
        
        # 2. Comparación
        self.ejecutar_comparacion()
        
        # 3. Reportes
        self.generar_reportes()
        
        logger.info("=" * 80)
        logger.info("✅ Ciclo completo finalizado")
        logger.info("=" * 80 + "\n")
    
    def modo_automatico(self):
        """Ejecuta el monitor en modo automático con schedule"""
        if not self.config['automatizacion']['enabled']:
            logger.warning("Modo automático deshabilitado en configuración")
            return
        
        # Configurar schedule según config
        frecuencia = self.config['automatizacion']['frecuencia_scraping']
        
        # Para simplificar, ejecutamos cada 6 horas
        schedule.every(6).hours.do(self.ejecutar_ciclo_completo)
        
        logger.info("⏰ Modo automático activado - Ejecutando cada 6 horas")
        logger.info("Presiona Ctrl+C para detener")
        
        # Ejecutar inmediatamente la primera vez
        self.ejecutar_ciclo_completo()
        
        # Loop de schedule
        try:
            while True:
                schedule.run_pending()
                time.sleep(60)  # Revisar cada minuto
        except KeyboardInterrupt:
            logger.info("\n👋 Monitor detenido por usuario")
    
    def inicializar_datos_demo(self):
        """Inicializa datos de demostración para el proyecto"""
        logger.info("🎬 Inicializando datos de demostración...")
        
        # Productos de ejemplo del mercado español
        productos_demo = [
            {
                'nombre': 'iPhone 15 Pro 256GB',
                'categoria': 'Smartphones',
                'marca': 'Apple',
                'modelo': 'iPhone 15 Pro',
                'sku_interno': 'APL-IP15P-256',
                'precio_actual': 1199.00
            },
            {
                'nombre': 'Samsung Galaxy S24 Ultra 512GB',
                'categoria': 'Smartphones',
                'marca': 'Samsung',
                'modelo': 'Galaxy S24 Ultra',
                'sku_interno': 'SAM-GS24U-512',
                'precio_actual': 1399.00
            },
            {
                'nombre': 'MacBook Air M3 13" 256GB',
                'categoria': 'Portátiles',
                'marca': 'Apple',
                'modelo': 'MacBook Air M3',
                'sku_interno': 'APL-MBA-M3-256',
                'precio_actual': 1299.00
            },
            {
                'nombre': 'Sony WH-1000XM5 Auriculares',
                'categoria': 'Auriculares',
                'marca': 'Sony',
                'modelo': 'WH-1000XM5',
                'sku_interno': 'SNY-WH1000XM5',
                'precio_actual': 349.00
            },
            {
                'nombre': 'iPad Pro 12.9" M2 256GB',
                'categoria': 'Tablets',
                'marca': 'Apple',
                'modelo': 'iPad Pro 12.9 M2',
                'sku_interno': 'APL-IPP-M2-256',
                'precio_actual': 1249.00
            }
        ]
        
        for producto in productos_demo:
            try:
                self.db.add_producto(**producto)
            except Exception as e:
                logger.debug(f"Producto {producto['nombre']} ya existe o error: {e}")
        
        # Agregar precios históricos de ejemplo
        from datetime import timedelta
        precios_demo = [
            {
                'producto': 'iPhone 15 Pro 256GB',
                'competidor': 'Amazon España',
                'precio': 1149.00,
                'moneda': 'EUR',
                'url': 'https://amazon.es/ejemplo',
                'disponible': True,
                'timestamp': (datetime.now() - timedelta(hours=2)).isoformat()
            },
            {
                'producto': 'iPhone 15 Pro 256GB',
                'competidor': 'El Corte Inglés',
                'precio': 1199.00,
                'moneda': 'EUR',
                'url': 'https://elcorteingles.es/ejemplo',
                'disponible': True,
                'timestamp': (datetime.now() - timedelta(hours=1)).isoformat()
            },
            {
                'producto': 'Samsung Galaxy S24 Ultra 512GB',
                'competidor': 'MediaMarkt',
                'precio': 1299.00,
                'moneda': 'EUR',
                'url': 'https://mediamarkt.es/ejemplo',
                'disponible': True,
                'timestamp': (datetime.now() - timedelta(hours=3)).isoformat()
            }
        ]
        
        for precio in precios_demo:
            try:
                self.db.save_precio_historico(precio)
            except Exception as e:
                logger.debug(f"Error guardando precio demo: {e}")
        
        logger.info("✅ Datos de demostración inicializados")


def main():
    """Función principal con CLI"""
    parser = argparse.ArgumentParser(
        description='Monitor de Precios E-commerce España'
    )
    
    parser.add_argument(
        '--scrape',
        action='store_true',
        help='Ejecutar solo scraping de precios'
    )
    
    parser.add_argument(
        '--compare',
        action='store_true',
        help='Ejecutar solo comparación de precios'
    )
    
    parser.add_argument(
        '--report',
        action='store_true',
        help='Generar reportes y exportar para Tableau'
    )
    
    parser.add_argument(
        '--auto',
        action='store_true',
        help='Ejecutar en modo automático (cada 6 horas)'
    )
    
    parser.add_argument(
        '--init-demo',
        action='store_true',
        help='Inicializar con datos de demostración'
    )
    
    parser.add_argument(
        '--full',
        action='store_true',
        help='Ejecutar ciclo completo una vez'
    )
    
    args = parser.parse_args()
    
    # Inicializar monitor
    monitor = PriceMonitor()
    
    # Ejecutar según argumentos
    if args.init_demo:
        monitor.inicializar_datos_demo()
    elif args.scrape:
        monitor.ejecutar_scraping()
    elif args.compare:
        monitor.ejecutar_comparacion()
    elif args.report:
        monitor.generar_reportes()
    elif args.auto:
        monitor.modo_automatico()
    elif args.full:
        monitor.ejecutar_ciclo_completo()
    else:
        # Sin argumentos, mostrar ayuda
        parser.print_help()
        print("\n💡 Sugerencias:")
        print("   python main.py --init-demo   (Inicializar datos de demostración)")
        print("   python main.py --full        (Ejecutar ciclo completo)")
        print("   python main.py --auto        (Modo automático cada 6 horas)")


if __name__ == "__main__":
    main()
