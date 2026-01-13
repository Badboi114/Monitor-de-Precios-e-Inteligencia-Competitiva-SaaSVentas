# 🚀 Guía de Instalación y Uso - Monitor de Precios E-commerce España

## 📋 Prerequisitos

### Software Requerido
- **Python 3.11+** (Recomendado 3.11 o superior)
- **Google Chrome** (para Selenium WebDriver)
- **Tableau Desktop** o **Tableau Public** (para visualizaciones)
- **Git** (opcional, para clonar repositorio)

### Conocimientos Recomendados
- Fundamentos de Python
- Conceptos básicos de SQL
- Familiaridad con línea de comandos
- Nociones de web scraping (opcional)

---

## 🔧 Instalación

### Paso 1: Clonar o Descargar el Proyecto

```powershell
# Opción 1: Clonar repositorio (si está en Git)
git clone <url-repositorio>
cd "Monitor de Precios e Inteligencia Competitiva (SaaSVentas)"

# Opción 2: Descomprimir ZIP descargado
# Navegar a la carpeta del proyecto
```

### Paso 2: Crear Entorno Virtual (Recomendado)

```powershell
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Si hay error de permisos en PowerShell:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Paso 3: Instalar Dependencias

```powershell
# Instalar todas las dependencias
pip install -r requirements.txt

# Verificar instalación
pip list
```

### Paso 4: Configurar ChromeDriver (para Selenium)

```powershell
# Opción 1: Instalar ChromeDriver automáticamente
pip install webdriver-manager

# Opción 2: Descargar manualmente
# Ir a: https://chromedriver.chromium.org/
# Descargar versión compatible con tu Chrome
# Agregar al PATH del sistema
```

### Paso 5: Crear Estructura de Directorios

```powershell
# Crear directorios necesarios
New-Item -ItemType Directory -Force -Path logs
New-Item -ItemType Directory -Force -Path data
New-Item -ItemType Directory -Force -Path dashboards/data
```

---

## ⚙️ Configuración

### 1. Archivo de Configuración (config/config.yaml)

El archivo ya viene preconfigurado, pero puedes personalizarlo:

```yaml
# Editar frecuencia de scraping
automatizacion:
  frecuencia_scraping: "0 */6 * * *"  # Cada 6 horas

# Configurar umbrales de alertas
alertas:
  umbral_diferencia_precio: 5  # Porcentaje
```

### 2. Configurar URLs de Productos (IMPORTANTE)

Editar `data/productos_monitorear.csv` con URLs reales:

```csv
nombre,url_amazon,url_elcorteingles,url_mediamarkt
iPhone 15 Pro 256GB,https://www.amazon.es/dp/REAL_ASIN,https://...,https://...
```

**⚠️ Nota:** El scraping de sitios reales puede requerir:
- Cumplir con los Terms of Service
- Usar proxies rotativos (para producción)
- Implementar rate limiting

---

## 🎯 Uso del Sistema

### Inicialización con Datos Demo

Para probar el sistema sin scraping real:

```powershell
# Inicializar base de datos con productos de ejemplo
python main.py --init-demo
```

Esto creará:
- 5 productos de ejemplo en la base de datos
- Precios históricos simulados
- Alertas de demostración

### Comandos Principales

#### 1. Ejecutar Scraping de Precios

```powershell
python main.py --scrape
```

Extrae precios de los competidores configurados y los guarda en la base de datos.

#### 2. Comparar Precios

```powershell
python main.py --compare
```

Compara nuestros precios con la competencia y genera alertas si es necesario.

#### 3. Generar Reportes

```powershell
python main.py --report
```

Genera:
- Reporte de texto en `logs/reporte_alertas_*.txt`
- CSVs para Tableau en `dashboards/data/`

#### 4. Ciclo Completo (Scraping + Comparación + Reportes)

```powershell
python main.py --full
```

Ejecuta todo el pipeline en un solo comando.

#### 5. Modo Automático

```powershell
python main.py --auto
```

Ejecuta el sistema en modo continuo, repitiendo el ciclo cada 6 horas.

**Para detener:** Presiona `Ctrl + C`

---

## 📊 Integración con Tableau

### Paso 1: Generar Datos para Tableau

```powershell
# Generar reportes y exportar CSVs
python main.py --report
```

Esto creará 3 archivos en `dashboards/data/`:
- `alertas_activas_*.csv`
- `precios_historicos_*.csv`
- `catalogo_productos_*.csv`

### Paso 2: Conectar Tableau

1. **Abrir Tableau Desktop/Public**
2. **Connect to Data → Text File**
3. **Seleccionar los 3 CSV generados**
4. **Crear relaciones:**
   - Tabla principal: `alertas_activas`
   - Relacionar con `precios_historicos` por `producto_nombre`
   - Relacionar con `catalogo_productos` por `nombre`

### Paso 3: Crear Dashboard

Seguir la guía en `dashboards/GUIA_TABLEAU.md` para:
- Diseñar las 4 páginas del dashboard
- Implementar campos calculados
- Configurar alertas visuales
- Agregar interactividad

### Paso 4: Automatizar Actualización

```powershell
# Script de actualización automática
# Ejecutar cada 30 minutos con Task Scheduler

python main.py --report
# Luego Tableau refresca automáticamente los datos
```

---

## 🐛 Troubleshooting

### Error: "ModuleNotFoundError"

```powershell
# Verificar que el entorno virtual esté activado
.\venv\Scripts\Activate.ps1

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Error: "ChromeDriver no encontrado"

```powershell
# Instalar webdriver-manager
pip install webdriver-manager

# O descargar manualmente y agregar al PATH
```

### Error: "Permission denied" en PowerShell

```powershell
# Permitir ejecución de scripts
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Scraping devuelve precios vacíos

**Causas comunes:**
1. **Cambios en la estructura HTML del sitio**
   - Solución: Actualizar selectores CSS en `src/scraper.py`

2. **Detección de bot**
   - Solución: Implementar delays más largos, rotar user-agents

3. **URL incorrecta o producto no disponible**
   - Solución: Verificar URLs en el CSV

### Base de datos bloqueada

```powershell
# Cerrar todas las conexiones activas
# Reiniciar el script
python main.py --full
```

---

## 🔒 Consideraciones Legales y Éticas

### Web Scraping Responsable

1. **Leer robots.txt:**
   ```
   https://www.amazon.es/robots.txt
   https://www.elcorteingles.es/robots.txt
   ```

2. **Respetar rate limits:**
   - Configurado en `config.yaml`: `delay_between_requests: 2`
   - No sobrecargar los servidores

3. **Uso de datos:**
   - Solo para análisis competitivo interno
   - No redistribuir datos scrapeados

4. **Alternativas legales:**
   - **APIs oficiales** (preferible)
   - **Servicios de datos** (Prisync, Competera)
   - **Web scraping ético** con permiso

### Para Uso en Portfolio

- Usar datos simulados/anonimizados
- Documentar que es un proyecto educativo
- No incluir URLs reales de competidores sin permiso

---

## 📈 Optimizaciones para Producción

### 1. Base de Datos en Servidor

```python
# Cambiar de SQLite a PostgreSQL
# En src/database.py:
engine = create_engine('postgresql://user:pass@host:5432/dbname')
```

### 2. Scraping Distribuido

- Usar **Scrapy** + **Scrapy Cloud**
- Implementar proxies rotativos
- Queue de tareas con **Celery + Redis**

### 3. Monitoreo y Logging

```python
# Integrar con Sentry para errores
import sentry_sdk
sentry_sdk.init("your-dsn")
```

### 4. API REST

```python
# Exponer datos vía FastAPI
# main.py ya incluye importación de FastAPI
# Implementar endpoints para consumir datos
```

---

## 📚 Recursos Adicionales

### Documentación
- [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Selenium Python](https://selenium-python.readthedocs.io/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [Tableau Desktop](https://help.tableau.com/)

### Cursos Recomendados
- Web Scraping con Python (Udemy)
- SQLAlchemy ORM (Real Python)
- Tableau Fundamentals (Tableau Learning)

### Comunidades
- r/datascience
- r/Python
- Tableau Community Forums

---

## 🎓 Para Tu Portfolio

### Checklist de Presentación

- [ ] README completo con capturas de pantalla
- [ ] Dashboard de Tableau publicado en Tableau Public
- [ ] Video demo (2-3 minutos) en YouTube/Loom
- [ ] Documentación técnica clara
- [ ] Código limpio y comentado
- [ ] Datos de ejemplo funcionales
- [ ] Explicación del valor de negocio

### Destacar en Entrevistas

**Preguntas esperadas:**
1. *"¿Cómo manejaste los cambios en las estructuras HTML?"*
   - Explicar uso de múltiples selectores CSS

2. *"¿Qué harías para escalar este sistema?"*
   - Mencionar: PostgreSQL, Scrapy, Celery, Docker

3. *"¿Cómo garantizas la calidad de los datos?"*
   - Validaciones, logging, alertas de errores

---

## 🆘 Soporte

### Issues Conocidos

Ver archivo `CHANGELOG.md` para lista de bugs conocidos y roadmap.

### Contacto

Para preguntas específicas sobre implementación:
- Crear issue en GitHub
- Revisar documentación de cada módulo
- Consultar logs en `logs/` para debugging

---

**¡Éxito con tu proyecto! 🚀**

*Recuerda: Este proyecto demuestra habilidades técnicas Y pensamiento de negocio. Enfatiza el ROI y el valor para la empresa en tu presentación.*
