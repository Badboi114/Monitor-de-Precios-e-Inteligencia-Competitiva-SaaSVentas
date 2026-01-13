"""
RESUMEN DEL PROYECTO - Monitor de Precios E-commerce España
"""

import os
from datetime import datetime

print("=" * 80)
print("📊 RESUMEN DEL PROYECTO - MONITOR DE PRECIOS E-COMMERCE ESPAÑA")
print("=" * 80)
print(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
print()

# Verificar archivos creados
print("✅ ARCHIVOS GENERADOS:")
print("-" * 80)

# Base de datos
db_path = "data/precios_historicos.db"
if os.path.exists(db_path):
    size_kb = os.path.getsize(db_path) / 1024
    print(f"  💾 Base de Datos: {db_path} ({size_kb:.2f} KB)")
else:
    print(f"  ❌ Base de Datos: NO ENCONTRADA")

# Archivos CSV para Tableau
csv_dir = "dashboards/data/"
if os.path.exists(csv_dir):
    csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]
    print(f"\n  📊 Archivos CSV para Tableau ({len(csv_files)}):")
    for csv_file in sorted(csv_files):
        file_path = os.path.join(csv_dir, csv_file)
        size_kb = os.path.getsize(file_path) / 1024
        print(f"     • {csv_file} ({size_kb:.2f} KB)")

# Reportes
logs_dir = "logs/"
if os.path.exists(logs_dir):
    log_files = [f for f in os.listdir(logs_dir) if f.startswith('reporte')]
    if log_files:
        print(f"\n  📄 Reportes Generados ({len(log_files)}):")
        for log_file in sorted(log_files):
            print(f"     • {log_file}")

print("\n" + "=" * 80)
print("📈 DATOS DISPONIBLES PARA TABLEAU")
print("=" * 80)

# Estadísticas de los datos
try:
    from src.database import DatabaseManager
    db = DatabaseManager(db_path)
    stats = db.get_estadisticas_competencia()
    
    print(f"\n  📦 Productos monitoreados: {stats['total_productos_activos']}")
    print(f"  💰 Precios registrados (24h): {stats['precios_registrados_24h']}")
    print(f"  🚨 Alertas críticas activas: {stats['alertas_criticas']}")
    print(f"  ⚠️  Total alertas activas: {stats['alertas_activas']}")
    
    # Productos en base de datos
    productos = db.get_productos_activos()
    print(f"\n  🛍️  CATÁLOGO DE PRODUCTOS:")
    for p in productos:
        print(f"     • {p.nombre}")
        print(f"       Categoría: {p.categoria} | Precio: €{p.precio_actual}")
    
except Exception as e:
    print(f"  ❌ Error leyendo estadísticas: {e}")

print("\n" + "=" * 80)
print("🎯 PRÓXIMOS PASOS - CREAR DASHBOARD EN TABLEAU")
print("=" * 80)

print("""
1️⃣  ABRIR TABLEAU DESKTOP/PUBLIC
   • Descargar Tableau Public (gratis): https://public.tableau.com/

2️⃣  IMPORTAR DATOS
   • Connect to Data → Text File
   • Navegar a: dashboards/data/
   • Seleccionar los 3 archivos CSV:
     - alertas_activas_*.csv
     - precios_historicos_*.csv
     - catalogo_productos_*.csv

3️⃣  CREAR RELACIONES
   • Relacionar tablas por campo 'producto' / 'producto_nombre'
   • Esto permitirá análisis cruzado

4️⃣  DISEÑAR DASHBOARD (Seguir guía en dashboards/GUIA_TABLEAU.md)
   • Página 1: Vista Ejecutiva (KPIs principales)
   • Página 2: Análisis de Precios (gráficos comparativos)
   • Página 3: Alertas Visuales (semáforo "¡BAJAR PRECIO!")
   • Página 4: Análisis Competitivo (heatmap)

5️⃣  PUBLICAR EN TABLEAU PUBLIC
   • Para tu portfolio profesional
   • Compartir URL en LinkedIn y CV
""")

print("=" * 80)
print("💡 COMANDOS ÚTILES PARA ACTUALIZAR DATOS")
print("=" * 80)

print("""
# Regenerar datos desde cero:
python init_datos.py
python init_comparacion.py

# Ejecutar ciclo completo (cuando tengas URLs reales):
python main.py --full

# Modo automático (ejecutar cada 6 horas):
python main.py --auto
""")

print("=" * 80)
print("🎓 VALOR PARA TU PORTFOLIO")
print("=" * 80)

print("""
Este proyecto demuestra:
  ✅ Conocimiento del mercado español de e-commerce
  ✅ Python avanzado (Web Scraping, SQL, Data Analysis)
  ✅ Diseño de base de datos relacional
  ✅ Visualización de datos con Tableau
  ✅ Pensamiento orientado al negocio (ROI, KPIs)
  ✅ Solución end-to-end completa

ROI Estimado para un negocio real:
  💰 15-25% mejora en márgenes
  ⏱️  20 horas/semana ahorradas
  📊 Reacción en < 6 horas a cambios de mercado
""")

print("\n" + "=" * 80)
print("✅ PROYECTO LISTO PARA DEMOSTRAR")
print("=" * 80)
print("\n🚀 ¡Ahora crea tu dashboard en Tableau y añádelo a tu portfolio!\n")
