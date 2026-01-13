# 📝 Casos de Uso y Ejemplos Prácticos

## 🎯 Escenarios Reales de Negocio

### Caso 1: Detección de Guerra de Precios

**Situación:**
Amazon España lanza una promoción agresiva en smartphones flagship.

**Detección Automática:**
```
🚨 ALERTA CRÍTICA - 08/01/2026 14:30
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Producto: iPhone 15 Pro 256GB
Competidor: Amazon España
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Nuestro precio: €1,199.00
Precio Amazon:  €1,049.00
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DIFERENCIA: +14.3% MÁS CARO
Pérdida estimada: €450/día
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 ACCIÓN: ¡BAJAR PRECIO INMEDIATAMENTE!
   Precio recomendado: €1,045 (competitivo)
   Nuevo margen: 12% (aceptable)
```

**Acción del Equipo:**
1. Gerente recibe alerta en Tableau (dashboard actualizado cada 30 min)
2. Revisa histórico: Amazon bajó precio hace 2 horas
3. Aprueba ajuste de precio automático
4. Sistema actualiza precio en tienda online
5. Tiempo de reacción: 45 minutos vs 2-3 días manual

**Resultado:**
- Recuperación de competitividad en < 1 hora
- Evitada pérdida de €3,150 en 7 días
- Mantenimiento de market share

---

### Caso 2: Oportunidad de Margen

**Situación:**
El Corte Inglés sube precios en categoría tablets.

**Detección Automática:**
```
✅ OPORTUNIDAD - 08/01/2026 09:15
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Producto: iPad Pro 12.9" M2 256GB
Competidor: El Corte Inglés
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Nuestro precio: €1,249.00
Precio ECI:     €1,349.00
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DIFERENCIA: -7.4% MÁS BARATO
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 OPORTUNIDAD: Podemos subir precio
   Precio sugerido: €1,319 (mantener ventaja)
   Incremento margen: +5.6%
```

**Acción del Equipo:**
1. Revisar tendencia: ¿Es temporal o cambio permanente?
2. Verificar otros competidores (Amazon, MediaMarkt)
3. Decisión: Subir precio a €1,299 (conservador)
4. Ganancia adicional: €50 por unidad vendida

**Resultado:**
- Incremento de margen sin perder competitividad
- €1,200 adicionales en el mes (estimado 24 unidades)

---

### Caso 3: Análisis de Tendencias

**Pregunta de Negocio:**
*"¿Cuál es la mejor estrategia de precios para Black Friday?"*

**Análisis con el Sistema:**

```python
# Ejecutar análisis de tendencias
python -c "
from src.comparador import PriceComparator
from datetime import datetime, timedelta

comp = PriceComparator()

# Analizar últimos 30 días de noviembre (pre-Black Friday)
productos = ['iPhone 15 Pro 256GB', 'MacBook Air M3', 'Samsung Galaxy S24']

for producto in productos:
    tendencias = comp.analizar_tendencias(producto, dias=30)
    print(f'\n📊 {producto}')
    for competidor, data in tendencias['tendencias'].items():
        print(f'  {competidor}:')
        print(f'    Variación: {data[\"variacion_porcentual\"]}%')
        print(f'    Precio mínimo histórico: €{data[\"precio_minimo\"]}')
"
```

**Output:**
```
📊 iPhone 15 Pro 256GB
  Amazon España:
    Variación: -8.5%
    Precio mínimo histórico: €1,049
  
  El Corte Inglés:
    Variación: -5.2%
    Precio mínimo histórico: €1,099

  MediaMarkt:
    Variación: -6.8%
    Precio mínimo histórico: €1,069

💡 INSIGHT: Competidores bajan precios gradualmente pre-BF
   Estrategia recomendada: Precio agresivo €1,045 para liderar
   Timing: Lanzar 48h antes que competencia
```

---

### Caso 4: Recomendación de Precio Óptimo

**Situación:**
Lanzamiento de nuevo producto: Sony WH-1000XM6 Auriculares

**Consulta al Sistema:**
```python
# Recomendar precio basado en competencia
from src.comparador import PriceComparator

comp = PriceComparator()
recomendacion = comp.recomendar_precio_optimo(
    'Sony WH-1000XM5 Auriculares',  # Producto similar
    margen_objetivo=0.20  # 20% margen deseado
)
```

**Output:**
```json
{
  "producto": "Sony WH-1000XM5 Auriculares",
  "precio_actual": 349.00,
  "estadisticas_mercado": {
    "precio_min": 329.00,
    "precio_max": 379.00,
    "precio_promedio": 352.33
  },
  "estrategias_recomendadas": {
    "agresiva": {
      "precio": 322.42,
      "descripcion": "Ser el más barato del mercado",
      "impacto": "Alto volumen, menor margen",
      "margen_estimado": 15.0,
      "diferencia_vs_actual": -7.6
    },
    "competitiva": {
      "precio": 348.81,
      "descripcion": "Precio promedio del mercado",
      "impacto": "Equilibrio volumen-margen",
      "margen_estimado": 20.0,
      "diferencia_vs_actual": -0.05
    },
    "premium": {
      "precio": 369.95,
      "descripcion": "Posicionamiento premium",
      "impacto": "Mayor margen, menor volumen",
      "margen_estimado": 25.0,
      "diferencia_vs_actual": 6.0
    }
  }
}
```

**Decisión:**
- Estrategia **COMPETITIVA**: €348.81
- Justificación: Equilibrio entre margen y volumen para producto nuevo
- Ajustar después de 2 semanas según performance

---

## 📊 Ejemplos de Queries SQL

### Query 1: Top 10 Productos con Mayor Diferencia de Precio

```sql
-- Ejecutar en base de datos
SELECT 
    p.nombre AS producto,
    p.precio_actual AS nuestro_precio,
    AVG(ph.precio) AS precio_promedio_competencia,
    ((p.precio_actual - AVG(ph.precio)) / AVG(ph.precio) * 100) AS diferencia_pct,
    COUNT(DISTINCT ph.competidor) AS num_competidores
FROM productos p
JOIN precios_historicos ph ON p.nombre = ph.producto_nombre
WHERE ph.timestamp >= datetime('now', '-24 hours')
  AND p.activo = 1
GROUP BY p.nombre, p.precio_actual
HAVING diferencia_pct > 5
ORDER BY diferencia_pct DESC
LIMIT 10;
```

**Output Esperado:**
```
producto                          | nuestro_precio | precio_prom | diferencia_pct | num_competidores
----------------------------------|----------------|-------------|----------------|------------------
iPhone 15 Pro 256GB               | 1199.00        | 1066.00     | 12.48          | 3
MacBook Air M3 13" 256GB          | 1299.00        | 1189.67     | 9.19           | 2
Samsung Galaxy S24 Ultra 512GB    | 1399.00        | 1299.00     | 7.70           | 1
...
```

### Query 2: Evolución Semanal de Competitividad

```sql
-- Índice de competitividad por semana
WITH weekly_stats AS (
    SELECT 
        strftime('%Y-W%W', ph.timestamp) AS semana,
        p.nombre AS producto,
        p.precio_actual,
        AVG(ph.precio) AS avg_competencia
    FROM productos p
    JOIN precios_historicos ph ON p.nombre = ph.producto_nombre
    WHERE ph.timestamp >= datetime('now', '-30 days')
    GROUP BY semana, p.nombre, p.precio_actual
)
SELECT 
    semana,
    COUNT(*) AS total_productos,
    SUM(CASE WHEN precio_actual <= avg_competencia * 1.05 THEN 1 ELSE 0 END) AS productos_competitivos,
    ROUND(
        (SUM(CASE WHEN precio_actual <= avg_competencia * 1.05 THEN 1 ELSE 0 END) * 100.0) / COUNT(*),
        2
    ) AS indice_competitividad
FROM weekly_stats
GROUP BY semana
ORDER BY semana;
```

---

## 🤖 Automatización con Scheduler

### Script de Automatización Completo

**Archivo: `scheduler_windows.ps1`**

```powershell
# Script para Windows Task Scheduler
# Ejecutar cada 6 horas

# Configuración
$ProjectPath = "C:\...\Monitor de Precios e Inteligencia Competitiva (SaaSVentas)"
$LogFile = Join-Path $ProjectPath "logs\scheduler_$(Get-Date -Format 'yyyyMMdd').log"

# Función de logging
function Write-Log {
    param($Message)
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$Timestamp - $Message" | Add-Content $LogFile
    Write-Host "$Timestamp - $Message"
}

# Cambiar al directorio del proyecto
Set-Location $ProjectPath
Write-Log "Iniciando ejecución programada"

# Activar entorno virtual
& ".\venv\Scripts\Activate.ps1"

# Ejecutar ciclo completo
Write-Log "Ejecutando scraping y análisis..."
python main.py --full 2>&1 | Add-Content $LogFile

# Verificar si hay alertas críticas
$alertas = python -c "from src.database import DatabaseManager; db = DatabaseManager(); stats = db.get_estadisticas_competencia(); print(stats['alertas_criticas'])" 2>&1

if ($alertas -gt 5) {
    Write-Log "⚠️  ALERTA: $alertas alertas críticas detectadas"
    
    # Enviar email (opcional)
    # Send-MailMessage -To "gerente@tienda.es" -From "monitor@tienda.es" -Subject "Alertas Críticas de Precios" -Body "Se detectaron $alertas alertas críticas. Revisar dashboard." -SmtpServer "smtp.gmail.com"
}

Write-Log "Ejecución completada exitosamente"
```

**Configurar en Task Scheduler:**

```powershell
# Crear tarea programada (ejecutar como Administrador)
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-File C:\path\to\scheduler_windows.ps1"
$trigger = New-ScheduledTaskTrigger -Daily -At 6:00AM
$trigger2 = New-ScheduledTaskTrigger -Daily -At 12:00PM
$trigger3 = New-ScheduledTaskTrigger -Daily -At 6:00PM
$trigger4 = New-ScheduledTaskTrigger -Daily -At 12:00AM

$principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

Register-ScheduledTask -TaskName "MonitorPreciosEcommerce" -Action $action -Trigger $trigger,$trigger2,$trigger3,$trigger4 -Principal $principal -Description "Monitor automático de precios cada 6 horas"
```

---

## 📧 Integración con Email (Opcional)

### Configuración de Alertas por Email

**Archivo: `src/email_notifier.py`**

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
import yaml

class EmailNotifier:
    def __init__(self, config_path: str = "config/config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.email_config = self.config['email']
    
    def enviar_alerta_critica(self, alertas: List[dict]):
        """Envía email con alertas críticas"""
        
        if not self.email_config['enabled']:
            return
        
        # Construir mensaje HTML
        html = """
        <html>
        <body>
            <h2>🚨 Alertas Críticas de Precios</h2>
            <p>Se detectaron <strong>{}</strong> alertas críticas que requieren atención inmediata:</p>
            <table border="1" cellpadding="10">
                <tr style="background-color: #dc3545; color: white;">
                    <th>Producto</th>
                    <th>Competidor</th>
                    <th>Nuestro Precio</th>
                    <th>Precio Competidor</th>
                    <th>Diferencia</th>
                </tr>
        """.format(len(alertas))
        
        for alerta in alertas:
            html += f"""
                <tr>
                    <td>{alerta['producto_nombre']}</td>
                    <td>{alerta['competidor']}</td>
                    <td>€{alerta['precio_nuestro']:.2f}</td>
                    <td>€{alerta['precio_competidor']:.2f}</td>
                    <td style="color: red; font-weight: bold;">+{alerta['diferencia_porcentual']:.1f}%</td>
                </tr>
            """
        
        html += """
            </table>
            <p><a href="http://localhost:8501">Ver Dashboard Completo</a></p>
        </body>
        </html>
        """
        
        # Configurar mensaje
        mensaje = MIMEMultipart('alternative')
        mensaje['Subject'] = f"🚨 {len(alertas)} Alertas Críticas de Precios"
        mensaje['From'] = self.email_config['from_email']
        mensaje['To'] = ', '.join(self.email_config['to_emails'])
        
        mensaje.attach(MIMEText(html, 'html'))
        
        # Enviar
        try:
            with smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls()
                server.login(self.email_config['from_email'], self.email_config['password'])
                server.send_message(mensaje)
            
            print(f"✅ Email enviado a {len(self.email_config['to_emails'])} destinatarios")
        except Exception as e:
            print(f"❌ Error enviando email: {e}")
```

---

## 🎓 Ejercicios Propuestos

### Ejercicio 1: Análisis de Elasticidad de Precio

**Objetivo:** Determinar cómo cambios en precio afectan las ventas.

**Tareas:**
1. Agregar campo `ventas_diarias` a tabla `productos`
2. Crear función que correlacione cambios de precio con ventas
3. Visualizar en Tableau con scatter plot

**Código de Inicio:**
```python
def analizar_elasticidad(producto_nombre: str, dias: int = 30):
    # Tu código aquí
    pass
```

### Ejercicio 2: Predicción de Precios con ML

**Objetivo:** Predecir el precio que pondrá un competidor en los próximos días.

**Herramientas:** Prophet o ARIMA

**Pasos:**
1. Extraer serie temporal de precios de Amazon
2. Entrenar modelo Prophet
3. Predecir próximos 7 días
4. Comparar con precios reales para validar

---

## 📱 Bonus: Dashboard Móvil (Tableau Mobile)

### Layout Optimizado para Móvil

**Vista de Gerente (Single Screen):**
```
┌─────────────────────────────┐
│  MONITOR DE PRECIOS         │
├─────────────────────────────┤
│  📊 Índice: 78% ✅          │
│  🚨 Críticas: 3             │
├─────────────────────────────┤
│  ⚠️  ACCIÓN REQUERIDA       │
│                             │
│  📱 iPhone 15 Pro           │
│  Amazon: €1,049 (-14%)      │
│  [REVISAR AHORA]            │
├─────────────────────────────┤
│  ✅ Competitivos: 18        │
│  ⚡ Advertencias: 4         │
└─────────────────────────────┘
```

**Configuración:**
1. En Tableau: Dashboard → Device Preview
2. Seleccionar "Phone"
3. Reorganizar elementos para pantalla vertical
4. Priorizar KPIs y alertas críticas

---

**¡Estos casos de uso demuestran el valor práctico de tu proyecto! 💼**
