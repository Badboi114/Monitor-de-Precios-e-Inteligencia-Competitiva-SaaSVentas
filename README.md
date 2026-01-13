# 📊 Monitor de Precios - E-commerce España

## 🎯 Problema de Negocio
Una tienda en Madrid necesita monitorear los precios de sus competidores directos (Amazon España, El Corte Inglés, MediaMarkt) para mantener ventaja competitiva y optimizar su estrategia de precios en tiempo real.

## 💡 Solución
Sistema automatizado de inteligencia competitiva que:
- ✅ Extrae precios de competidores en tiempo real
- ✅ Almacena histórico de precios en base de datos SQL
- ✅ Compara precios automáticamente
- ✅ Genera alertas visuales cuando la competencia es más barata
- ✅ Calcula métricas clave: diferencia porcentual, tendencias, oportunidades

## 🏗️ Arquitectura del Proyecto

```
Monitor-Precios-Ecommerce/
│
├── data/
│   ├── precios_historicos.db      # Base de datos SQLite
│   └── productos_monitorear.csv   # Catálogo de productos
│
├── src/
│   ├── scraper.py                 # Web scraping de competidores
│   ├── database.py                # Gestión de base de datos
│   ├── comparador.py              # Motor de comparación
│   └── alertas.py                 # Sistema de alertas
│
├── notebooks/
│   └── analisis_competencia.ipynb # Análisis exploratorio
│
├── dashboards/
│   └── tableau_alertas.twb        # Dashboard Tableau
│
├── config/
│   └── config.yaml                # Configuración del sistema
│
├── requirements.txt
└── main.py                        # Orquestador principal
```

## 🚀 Características Principales

### 1. Web Scraping Inteligente
- Extracción de precios de múltiples fuentes
- Manejo de errores y reintentos
- Respeto de robots.txt y rate limiting

### 2. Base de Datos Histórica
- Almacenamiento eficiente en SQLite
- Tracking de cambios de precio
- Consultas optimizadas

### 3. Motor de Comparación
- Algoritmos de comparación en tiempo real
- Cálculo de diferencias porcentuales
- Identificación de oportunidades

### 4. Sistema de Alertas
- Alertas visuales en Tableau
- Notificaciones por email (opcional)
- Clasificación por urgencia

## 📈 KPIs del Dashboard

1. **Diferencia de Precio (%)**
   - Verde: Más barato que competencia
   - Rojo: Más caro que competencia

2. **Índice de Competitividad**
   - Métrica: % de productos con mejor precio

3. **Oportunidades de Ajuste**
   - Productos que requieren acción inmediata

4. **Tendencias de Mercado**
   - Evolución histórica de precios

## 🛠️ Tecnologías Utilizadas

- **Python 3.11+**: Core del sistema
- **BeautifulSoup4 / Selenium**: Web scraping
- **SQLite**: Base de datos
- **Pandas**: Análisis de datos
- **Tableau**: Visualización y alertas
- **Schedule**: Automatización

## 📦 Instalación

```bash
pip install -r requirements.txt
```

## ▶️ Uso

```bash
# Ejecutar scraping manual
python main.py --scrape

# Ejecutar comparación
python main.py --compare

# Modo automático (cada 6 horas)
python main.py --auto
```

## 📊 Valor de Negocio

- **ROI Estimado**: 15-25% en optimización de márgenes
- **Tiempo Ahorrado**: 20 horas/semana en investigación manual
- **Ventaja Competitiva**: Reacción en menos de 6 horas a cambios de mercado

## 🎓 Demuestra en Tu Portfolio

Este proyecto evidencia:
✅ Conocimiento del mercado español de e-commerce
✅ Habilidades técnicas avanzadas (Python, SQL, Web Scraping)
✅ Pensamiento orientado al negocio y ROI
✅ Capacidad de crear soluciones end-to-end

---

**Autor**: Analista de Datos - Especialista en Inteligencia Competitiva  
**Fecha**: Enero 2026  
**Mercado Objetivo**: E-commerce España
