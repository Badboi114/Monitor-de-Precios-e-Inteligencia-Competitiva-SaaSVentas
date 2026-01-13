"""
Script de Inicialización Rápida - Datos Demo
Genera datos de demostración para el proyecto
"""

import os
import sys
from datetime import datetime, timedelta

# Crear directorios necesarios
os.makedirs("logs", exist_ok=True)
os.makedirs("data", exist_ok=True)
os.makedirs("dashboards/data", exist_ok=True)

print("=" * 80)
print("🚀 INICIALIZANDO MONITOR DE PRECIOS - DATOS DEMO")
print("=" * 80)

# Importar módulos
print("\n📦 Importando módulos...")
try:
    from src.database import DatabaseManager
    print("✅ DatabaseManager importado")
except Exception as e:
    print(f"❌ Error importando DatabaseManager: {e}")
    sys.exit(1)

# Inicializar base de datos
print("\n💾 Inicializando base de datos...")
try:
    db = DatabaseManager("data/precios_historicos.db")
    print("✅ Base de datos creada: data/precios_historicos.db")
except Exception as e:
    print(f"❌ Error creando base de datos: {e}")
    sys.exit(1)

# Agregar productos de ejemplo
print("\n🛍️  Agregando productos de demostración...")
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

for i, producto in enumerate(productos_demo, 1):
    try:
        db.add_producto(**producto)
        print(f"  ✅ {i}. {producto['nombre']}")
    except Exception as e:
        print(f"  ⚠️  {i}. {producto['nombre']} (ya existe)")

# Agregar precios históricos de ejemplo
print("\n💰 Agregando precios históricos de competidores...")
precios_demo = [
    # iPhone 15 Pro
    {
        'producto': 'iPhone 15 Pro 256GB',
        'competidor': 'Amazon España',
        'precio': 1049.00,  # Más barato que nosotros
        'moneda': 'EUR',
        'url': 'https://amazon.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=2)).isoformat()
    },
    {
        'producto': 'iPhone 15 Pro 256GB',
        'competidor': 'El Corte Inglés',
        'precio': 1199.00,  # Igual que nosotros
        'moneda': 'EUR',
        'url': 'https://elcorteingles.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=1)).isoformat()
    },
    {
        'producto': 'iPhone 15 Pro 256GB',
        'competidor': 'MediaMarkt',
        'precio': 1149.00,  # Más barato que nosotros
        'moneda': 'EUR',
        'url': 'https://mediamarkt.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(minutes=30)).isoformat()
    },
    # Samsung Galaxy S24
    {
        'producto': 'Samsung Galaxy S24 Ultra 512GB',
        'competidor': 'Amazon España',
        'precio': 1299.00,  # Más barato
        'moneda': 'EUR',
        'url': 'https://amazon.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=3)).isoformat()
    },
    {
        'producto': 'Samsung Galaxy S24 Ultra 512GB',
        'competidor': 'MediaMarkt',
        'precio': 1349.00,  # Competitivo
        'moneda': 'EUR',
        'url': 'https://mediamarkt.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=1)).isoformat()
    },
    # MacBook Air
    {
        'producto': 'MacBook Air M3 13" 256GB',
        'competidor': 'Amazon España',
        'precio': 1189.00,  # Más barato
        'moneda': 'EUR',
        'url': 'https://amazon.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=4)).isoformat()
    },
    {
        'producto': 'MacBook Air M3 13" 256GB',
        'competidor': 'El Corte Inglés',
        'precio': 1299.00,  # Igual
        'moneda': 'EUR',
        'url': 'https://elcorteingles.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=2)).isoformat()
    },
    # Sony Auriculares
    {
        'producto': 'Sony WH-1000XM5 Auriculares',
        'competidor': 'Amazon España',
        'precio': 329.00,  # Más barato
        'moneda': 'EUR',
        'url': 'https://amazon.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=5)).isoformat()
    },
    {
        'producto': 'Sony WH-1000XM5 Auriculares',
        'competidor': 'MediaMarkt',
        'precio': 339.00,  # Competitivo
        'moneda': 'EUR',
        'url': 'https://mediamarkt.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=1)).isoformat()
    },
    # iPad Pro
    {
        'producto': 'iPad Pro 12.9" M2 256GB',
        'competidor': 'El Corte Inglés',
        'precio': 1349.00,  # Más caro que nosotros!
        'moneda': 'EUR',
        'url': 'https://elcorteingles.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=3)).isoformat()
    },
    {
        'producto': 'iPad Pro 12.9" M2 256GB',
        'competidor': 'MediaMarkt',
        'precio': 1259.00,  # Ligeramente más caro
        'moneda': 'EUR',
        'url': 'https://mediamarkt.es/ejemplo',
        'disponible': True,
        'timestamp': (datetime.now() - timedelta(hours=2)).isoformat()
    },
]

for i, precio in enumerate(precios_demo, 1):
    try:
        db.save_precio_historico(precio)
        print(f"  ✅ {i}. {precio['competidor']}: {precio['producto']} - €{precio['precio']}")
    except Exception as e:
        print(f"  ❌ {i}. Error guardando precio: {e}")

# Mostrar estadísticas
print("\n📊 ESTADÍSTICAS DE LA BASE DE DATOS")
print("-" * 80)
stats = db.get_estadisticas_competencia()
print(f"  📦 Productos activos: {stats['total_productos_activos']}")
print(f"  💰 Precios registrados (24h): {stats['precios_registrados_24h']}")
print(f"  ⚠️  Alertas activas: {stats['alertas_activas']}")
print(f"  🚨 Alertas críticas: {stats['alertas_criticas']}")

print("\n" + "=" * 80)
print("✅ INICIALIZACIÓN COMPLETADA EXITOSAMENTE")
print("=" * 80)
print("\n💡 Próximo paso: python init_comparacion.py")
