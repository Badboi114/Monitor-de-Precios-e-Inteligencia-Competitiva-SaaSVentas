"""
Script de Comparación y Generación de Alertas
Analiza precios y crea reportes para Tableau
"""

import os
import sys
from datetime import datetime

print("=" * 80)
print("🔍 EJECUTANDO COMPARACIÓN DE PRECIOS Y GENERACIÓN DE ALERTAS")
print("=" * 80)

# Importar módulos
print("\n📦 Importando módulos...")
try:
    from src.database import DatabaseManager
    from src.comparador import PriceComparator
    from src.alertas import AlertSystem
    print("✅ Módulos importados correctamente")
except Exception as e:
    print(f"❌ Error importando módulos: {e}")
    sys.exit(1)

# Inicializar componentes
print("\n⚙️  Inicializando componentes...")
try:
    db = DatabaseManager("data/precios_historicos.db")
    comparador = PriceComparator()
    alert_system = AlertSystem()
    print("✅ Componentes inicializados")
except Exception as e:
    print(f"❌ Error inicializando: {e}")
    sys.exit(1)

# Ejecutar comparación
print("\n🔍 Comparando precios con competencia...")
try:
    reporte = comparador.generar_reporte_competitividad()
    
    if 'error' not in reporte:
        print("✅ Comparación completada exitosamente")
        print(f"\n📊 RESULTADOS:")
        print(f"  • Productos analizados: {reporte['resumen']['total_productos_analizados']}")
        print(f"  • Total comparaciones: {reporte['resumen']['total_comparaciones']}")
        print(f"  • Índice competitividad: {reporte['resumen']['indice_competitividad']}%")
        print(f"\n🚨 ALERTAS:")
        print(f"  • Críticas: {reporte['alertas']['criticas']}")
        print(f"  • Advertencias: {reporte['alertas']['advertencias']}")
        print(f"  • Competitivos: {reporte['alertas']['competitivos']}")
    else:
        print(f"⚠️  {reporte['error']}")
except Exception as e:
    print(f"❌ Error en comparación: {e}")
    import traceback
    traceback.print_exc()

# Generar reportes
print("\n📊 Generando reportes para Tableau...")
try:
    # Reporte de texto
    reporte_texto = alert_system.generar_reporte_texto()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    reporte_file = f"logs/reporte_alertas_{timestamp}.txt"
    
    os.makedirs("logs", exist_ok=True)
    with open(reporte_file, 'w', encoding='utf-8') as f:
        f.write(reporte_texto)
    print(f"✅ Reporte guardado: {reporte_file}")
    
    # Mostrar reporte en consola
    print("\n" + "=" * 80)
    print(reporte_texto)
    print("=" * 80)
    
except Exception as e:
    print(f"❌ Error generando reporte texto: {e}")
    import traceback
    traceback.print_exc()

# Exportar para Tableau
print("\n📁 Exportando datos para Tableau...")
try:
    archivos = alert_system.exportar_para_tableau("dashboards/data/")
    print(f"✅ Exportación completada: {len(archivos)} archivos generados")
    print("\n📄 Archivos creados:")
    for tipo, ruta in archivos.items():
        print(f"  • {tipo}: {os.path.basename(ruta)}")
except Exception as e:
    print(f"❌ Error exportando para Tableau: {e}")
    import traceback
    traceback.print_exc()

# Estadísticas finales
print("\n📊 ESTADÍSTICAS FINALES")
print("-" * 80)
stats = db.get_estadisticas_competencia()
print(f"  📦 Productos activos: {stats['total_productos_activos']}")
print(f"  💰 Precios registrados (24h): {stats['precios_registrados_24h']}")
print(f"  ⚠️  Alertas activas: {stats['alertas_activas']}")
print(f"  🚨 Alertas críticas: {stats['alertas_criticas']}")

print("\n" + "=" * 80)
print("✅ PROCESO COMPLETADO EXITOSAMENTE")
print("=" * 80)
print("\n💡 Los archivos CSV están listos en: dashboards/data/")
print("   Importa estos archivos en Tableau para crear el dashboard")
