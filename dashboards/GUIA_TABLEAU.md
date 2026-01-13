# 📊 Dashboard Tableau - Monitor de Precios E-commerce España

## 🎯 Objetivo del Dashboard
Proporcionar visibilidad en tiempo real de la posición competitiva de precios y alertas accionables para toma de decisiones.

## 📁 Fuentes de Datos

### 1. **alertas_activas_[timestamp].csv**
Contiene todas las alertas generadas por diferencias de precio significativas.

**Campos:**
- `id`: ID único de la alerta
- `producto`: Nombre del producto
- `competidor`: Nombre del competidor
- `tipo`: Tipo de alerta (critica, advertencia, oportunidad)
- `precio_nuestro`: Nuestro precio actual
- `precio_competidor`: Precio del competidor
- `diferencia_pct`: Diferencia porcentual
- `diferencia_euros`: Diferencia en euros
- `mensaje`: Mensaje descriptivo
- `fecha`: Timestamp de la alerta
- `urgencia`: Nivel de urgencia (1-5)

### 2. **precios_historicos_[timestamp].csv**
Histórico de todos los precios capturados de competidores.

**Campos:**
- `id`: ID del registro
- `producto_nombre`: Nombre del producto
- `competidor`: Nombre del competidor
- `precio`: Precio registrado
- `moneda`: Moneda (EUR)
- `disponible`: Si el producto está disponible
- `timestamp`: Fecha y hora del registro

### 3. **catalogo_productos_[timestamp].csv**
Catálogo de productos monitoreados.

**Campos:**
- `nombre`: Nombre del producto
- `categoria`: Categoría del producto
- `marca`: Marca
- `modelo`: Modelo
- `precio_actual`: Nuestro precio actual

---

## 🎨 Estructura del Dashboard Tableau

### **Página 1: Vista Ejecutiva**

#### KPI Cards (Superior)
```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│  Índice de  │   Alertas   │   Alertas   │  Productos  │
│Competitividad│  Críticas   │  Activas    │ Monitoreados│
│    78%      │     3       │     12      │     25      │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

#### Gráfico Principal: Alertas por Tipo
- **Tipo:** Gráfico de barras horizontales
- **Dimensiones:** `tipo` (critica, advertencia, oportunidad)
- **Medidas:** `COUNT(id)`
- **Color:** Según tipo
  - Critica: Rojo (#FF0000)
  - Advertencia: Naranja (#FFA500)
  - Oportunidad: Verde (#00FF00)

#### Tabla de Alertas Críticas
- **Columnas:**
  - Producto
  - Competidor
  - Nuestro Precio
  - Precio Competidor
  - Diferencia %
  - Acción Recomendada
- **Filtro:** `tipo = 'critica'`
- **Formato condicional:** Resaltar diferencia > 10%

---

### **Página 2: Análisis de Precios**

#### Gráfico de Dispersión: Competitividad por Producto
- **Eje X:** Precio Nuestro
- **Eje Y:** Precio Promedio Competencia
- **Color:** Categoría
- **Tamaño:** Diferencia porcentual
- **Línea de referencia:** y = x (paridad de precios)

#### Gráfico de Tendencias: Evolución de Precios
- **Tipo:** Líneas múltiples
- **Eje X:** Timestamp (Fecha)
- **Eje Y:** Precio
- **Series:** Por competidor
- **Filtro interactivo:** Seleccionar producto

---

### **Página 3: Alertas Visuales (LA CLAVE DEL PROYECTO)**

#### 🚨 Semáforo de Alertas
```
┌────────────────────────────────────────┐
│  PRODUCTO: iPhone 15 Pro 256GB         │
├────────────────────────────────────────┤
│  🔴 Amazon España                      │
│     Nuestro: €1,199    Ellos: €1,049  │
│     DIFERENCIA: +14.3%                 │
│     ¡BAJAR PRECIO!                     │
├────────────────────────────────────────┤
│  🟢 El Corte Inglés                    │
│     Nuestro: €1,199    Ellos: €1,249  │
│     DIFERENCIA: -4.0%                  │
│     COMPETITIVO                        │
└────────────────────────────────────────┘
```

**Implementación en Tableau:**

1. **Campo Calculado: Estado_Visual**
```
IF [diferencia_pct] >= 10 THEN "🔴 BAJAR PRECIO"
ELSEIF [diferencia_pct] >= 5 THEN "🟡 REVISAR"
ELSE "🟢 COMPETITIVO"
END
```

2. **Campo Calculado: Color_Alerta**
```
IF [tipo] = 'critica' THEN '#FF0000'
ELSEIF [tipo] = 'advertencia' THEN '#FFA500'
ELSE '#00FF00'
END
```

3. **Visualización:**
   - Tabla con formato condicional
   - Colores de fondo según `Color_Alerta`
   - Texto en negrita para alertas críticas

#### Dashboard Interactivo con Filtros
- **Filtros:**
  - Categoría de producto
  - Competidor
  - Rango de fechas
  - Tipo de alerta
- **Acciones:**
  - Click en alerta → Mostrar histórico
  - Hover → Tooltip con detalles

---

### **Página 4: Análisis Competitivo**

#### Heatmap: Matriz de Competitividad
- **Filas:** Productos
- **Columnas:** Competidores
- **Color:** Diferencia porcentual
  - Verde oscuro: Más baratos que competidor
  - Rojo oscuro: Más caros que competidor

#### Gráfico de Barras: Top 10 Oportunidades
- Productos con mayor diferencia de precio vs competencia
- Ordenado por diferencia porcentual descendente

---

## 🎯 El Toque "Perfecto": Alertas Automáticas

### **Dashboard de Acción Inmediata**

#### Componente: Alerta Visual Destacada
```
┌─────────────────────────────────────────────┐
│           ⚠️  ACCIÓN REQUERIDA              │
├─────────────────────────────────────────────┤
│  3 productos requieren ajuste URGENTE       │
│                                             │
│  💰 Pérdida estimada: €2,450/día           │
│  📊 Impacto en competitividad: -12%        │
│                                             │
│  [VER DETALLES] [EXPORTAR REPORTE]         │
└─────────────────────────────────────────────┘
```

### **Campos Calculados Clave**

1. **Pérdida Estimada Diaria:**
```
// Asumiendo 10 ventas diarias promedio
IF [diferencia_pct] > 10 THEN
    ([precio_nuestro] - [precio_competidor]) * 10
ELSE 0
END
```

2. **Índice de Competitividad:**
```
// % de productos con precio competitivo
COUNTD(IF [diferencia_pct] <= 5 THEN [producto] END) / 
COUNTD([producto]) * 100
```

3. **Prioridad de Ajuste:**
```
IF [tipo] = 'critica' AND [urgencia] >= 4 THEN "ALTA"
ELSEIF [tipo] = 'advertencia' THEN "MEDIA"
ELSE "BAJA"
END
```

---

## 📊 Configuración de Actualización

### Tableau Desktop
1. **Conexión a datos:**
   - Data Source → Text File
   - Cargar los 3 CSV generados
   - Relacionar por campo `producto_nombre`

2. **Actualización:**
   - Ejecutar `python main.py --report`
   - Refrescar fuente de datos en Tableau
   - Frecuencia recomendada: Cada 30 minutos

### Tableau Server/Online (Producción)
1. **Programar actualización:**
   - Configure script Python para exportar a ubicación compartida
   - Tableau actualiza automáticamente cada 30 min
   
2. **Alertas de Tableau:**
   - Configurar alertas basadas en umbrales
   - Email automático si `alertas_criticas > 5`

---

## 🎨 Paleta de Colores Recomendada

```
Crítico:   #DC3545 (Rojo)
Urgente:   #FD7E14 (Naranja)
Atención:  #FFC107 (Amarillo)
Competitivo: #28A745 (Verde)
Óptimo:    #20C997 (Verde Azulado)

Fondo:     #F8F9FA (Gris Claro)
Texto:     #212529 (Negro Suave)
Acentos:   #007BFF (Azul)
```

---

## 💡 Tips para Demostrar en Portfolio

1. **Storytelling:** Crea una historia en Tableau mostrando:
   - Situación inicial → Detección de problema → Acción → Resultado

2. **Interactividad:** 
   - Agrega parámetros para simular diferentes escenarios
   - Botones de "¿Qué pasaría si bajo el precio X%?"

3. **Métricas de Negocio:**
   - Incluye ROI estimado de ajustes de precio
   - Impacto en ventas proyectadas

4. **Mobile-Friendly:**
   - Crea versión para tablet/móvil
   - Gerentes pueden ver alertas en cualquier lugar

---

## 📝 Checklist de Implementación

- [ ] Importar los 3 CSVs en Tableau
- [ ] Crear relaciones entre tablas
- [ ] Implementar campos calculados
- [ ] Diseñar página de Vista Ejecutiva
- [ ] Diseñar página de Alertas Visuales
- [ ] Configurar formato condicional
- [ ] Agregar filtros interactivos
- [ ] Probar actualización de datos
- [ ] Exportar como Tableau Workbook (.twbx)
- [ ] Publicar en Tableau Public (para portfolio)

---

## 🔗 Recursos Adicionales

- **Tableau Public:** Publicar dashboard para portfolio
- **Video Tutorial:** Grabar walkthrough del dashboard
- **Documentación:** Explicar decisiones de diseño

---

**¡Este dashboard demuestra que piensas en el dinero de la empresa! 💰**
