"""
Motor de Comparación de Precios
Analiza precios de competencia y genera insights accionables
"""

from typing import Dict, List, Tuple, Optional
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
import yaml
from src.database import DatabaseManager, Producto


class PriceComparator:
    """Comparador inteligente de precios de competencia"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Inicializa el comparador de precios
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.alertas_config = self.config['alertas']
        self.umbral_diferencia = self.alertas_config['umbral_diferencia_precio']
        
        self.db = DatabaseManager()
        logger.info("PriceComparator inicializado")
    
    def calcular_diferencia_porcentual(self, precio_nuestro: float, 
                                       precio_competidor: float) -> float:
        """
        Calcula la diferencia porcentual entre dos precios
        
        Args:
            precio_nuestro: Nuestro precio
            precio_competidor: Precio del competidor
            
        Returns:
            Diferencia porcentual (positivo = más caros, negativo = más baratos)
        """
        if precio_competidor == 0:
            return 0.0
        
        diferencia = ((precio_nuestro - precio_competidor) / precio_competidor) * 100
        return round(diferencia, 2)
    
    def clasificar_alerta(self, diferencia_porcentual: float) -> Tuple[str, str]:
        """
        Clasifica el tipo de alerta según la diferencia de precio
        
        Args:
            diferencia_porcentual: Diferencia porcentual calculada
            
        Returns:
            Tupla (tipo_alerta, color)
        """
        if diferencia_porcentual > 10:
            return ('critica', self.alertas_config['tipos']['critica']['color'])
        elif diferencia_porcentual > 5:
            return ('advertencia', self.alertas_config['tipos']['advertencia']['color'])
        else:
            return ('oportunidad', self.alertas_config['tipos']['oportunidad']['color'])
    
    def comparar_producto(self, producto_nombre: str) -> Dict:
        """
        Compara el precio de un producto con todos los competidores
        
        Args:
            producto_nombre: Nombre del producto a comparar
            
        Returns:
            Diccionario con resultados de comparación
        """
        # Obtener producto de nuestra base de datos
        session = self.db.get_session()
        try:
            producto = session.query(Producto).filter_by(
                nombre=producto_nombre, activo=True
            ).first()
            
            if not producto or not producto.precio_actual:
                logger.warning(f"Producto {producto_nombre} no encontrado o sin precio")
                return None
            
            precio_nuestro = producto.precio_actual
            
            # Obtener últimos precios de competidores
            competidores = ['Amazon España', 'El Corte Inglés', 'MediaMarkt']
            comparaciones = []
            
            for competidor in competidores:
                ultimo_precio = self.db.get_ultimo_precio_competidor(
                    producto_nombre, competidor
                )
                
                if ultimo_precio:
                    diferencia = self.calcular_diferencia_porcentual(
                        precio_nuestro, ultimo_precio.precio
                    )
                    tipo_alerta, color = self.clasificar_alerta(diferencia)
                    
                    comparacion = {
                        'competidor': competidor,
                        'precio_competidor': ultimo_precio.precio,
                        'precio_nuestro': precio_nuestro,
                        'diferencia_euros': round(precio_nuestro - ultimo_precio.precio, 2),
                        'diferencia_porcentual': diferencia,
                        'tipo_alerta': tipo_alerta,
                        'color': color,
                        'fecha_precio': ultimo_precio.timestamp,
                        'requiere_accion': diferencia > self.umbral_diferencia
                    }
                    
                    comparaciones.append(comparacion)
                    
                    # Generar alerta si es necesario
                    if comparacion['requiere_accion']:
                        mensaje = self.generar_mensaje_alerta(producto_nombre, comparacion)
                        self.db.create_alerta(
                            producto_nombre=producto_nombre,
                            competidor=competidor,
                            tipo_alerta=tipo_alerta,
                            precio_nuestro=precio_nuestro,
                            precio_competidor=ultimo_precio.precio,
                            diferencia_porcentual=diferencia,
                            mensaje=mensaje
                        )
            
            return {
                'producto': producto_nombre,
                'categoria': producto.categoria,
                'precio_actual': precio_nuestro,
                'comparaciones': comparaciones,
                'timestamp': datetime.now().isoformat()
            }
            
        finally:
            session.close()
    
    def generar_mensaje_alerta(self, producto: str, comparacion: Dict) -> str:
        """Genera un mensaje descriptivo para la alerta"""
        tipo = comparacion['tipo_alerta']
        diff_pct = comparacion['diferencia_porcentual']
        competidor = comparacion['competidor']
        precio_comp = comparacion['precio_competidor']
        
        if tipo == 'critica':
            return (f"🚨 ACCIÓN URGENTE: {producto} está {diff_pct}% más caro que "
                   f"{competidor} (€{precio_comp}). ¡BAJAR PRECIO!")
        elif tipo == 'advertencia':
            return (f"⚠️ REVISAR: {producto} está {diff_pct}% más caro que "
                   f"{competidor} (€{precio_comp}). Considerar ajuste.")
        else:
            return (f"✅ COMPETITIVO: {producto} tiene buen precio vs {competidor}.")
    
    def comparar_todos_productos(self) -> List[Dict]:
        """
        Compara todos los productos activos
        
        Returns:
            Lista de resultados de comparación
        """
        productos = self.db.get_productos_activos()
        resultados = []
        
        logger.info(f"Comparando {len(productos)} productos...")
        
        for producto in productos:
            resultado = self.comparar_producto(producto.nombre)
            if resultado:
                resultados.append(resultado)
        
        logger.info(f"Comparación completada: {len(resultados)} productos analizados")
        return resultados
    
    def generar_reporte_competitividad(self) -> Dict:
        """
        Genera un reporte general de competitividad
        
        Returns:
            Diccionario con métricas de competitividad
        """
        resultados = self.comparar_todos_productos()
        
        if not resultados:
            return {
                'error': 'No hay datos para generar reporte'
            }
        
        total_productos = len(resultados)
        total_comparaciones = sum(len(r['comparaciones']) for r in resultados)
        
        # Contar por tipo de alerta
        alertas_criticas = 0
        alertas_advertencia = 0
        productos_competitivos = 0
        
        for resultado in resultados:
            for comp in resultado['comparaciones']:
                if comp['tipo_alerta'] == 'critica':
                    alertas_criticas += 1
                elif comp['tipo_alerta'] == 'advertencia':
                    alertas_advertencia += 1
                else:
                    productos_competitivos += 1
        
        # Calcular índice de competitividad
        if total_comparaciones > 0:
            indice_competitividad = (productos_competitivos / total_comparaciones) * 100
        else:
            indice_competitividad = 0
        
        reporte = {
            'resumen': {
                'total_productos_analizados': total_productos,
                'total_comparaciones': total_comparaciones,
                'indice_competitividad': round(indice_competitividad, 2),
                'fecha_reporte': datetime.now().isoformat()
            },
            'alertas': {
                'criticas': alertas_criticas,
                'advertencias': alertas_advertencia,
                'competitivos': productos_competitivos
            },
            'detalle_productos': resultados
        }
        
        return reporte
    
    def analizar_tendencias(self, producto_nombre: str, dias: int = 7) -> Dict:
        """
        Analiza tendencias de precios para un producto
        
        Args:
            producto_nombre: Nombre del producto
            dias: Días hacia atrás a analizar
            
        Returns:
            Diccionario con análisis de tendencias
        """
        df = self.db.get_historico_dataframe(producto_nombre, dias)
        
        if df.empty:
            return {'error': 'No hay datos históricos suficientes'}
        
        # Análisis por competidor
        tendencias_competidor = {}
        
        for competidor in df['competidor'].unique():
            df_comp = df[df['competidor'] == competidor].copy()
            df_comp = df_comp.sort_values('timestamp')
            
            if len(df_comp) >= 2:
                precio_inicial = df_comp.iloc[0]['precio']
                precio_final = df_comp.iloc[-1]['precio']
                variacion = ((precio_final - precio_inicial) / precio_inicial) * 100
                
                tendencias_competidor[competidor] = {
                    'precio_inicial': round(precio_inicial, 2),
                    'precio_actual': round(precio_final, 2),
                    'variacion_porcentual': round(variacion, 2),
                    'tendencia': 'subida' if variacion > 0 else 'bajada' if variacion < 0 else 'estable',
                    'precio_minimo': round(df_comp['precio'].min(), 2),
                    'precio_maximo': round(df_comp['precio'].max(), 2),
                    'precio_promedio': round(df_comp['precio'].mean(), 2),
                    'num_cambios': len(df_comp)
                }
        
        return {
            'producto': producto_nombre,
            'periodo_dias': dias,
            'tendencias': tendencias_competidor,
            'analisis_fecha': datetime.now().isoformat()
        }
    
    def recomendar_precio_optimo(self, producto_nombre: str, 
                                 margen_objetivo: float = 0.15) -> Dict:
        """
        Recomienda un precio óptimo basado en la competencia
        
        Args:
            producto_nombre: Nombre del producto
            margen_objetivo: Margen de beneficio deseado (0.15 = 15%)
            
        Returns:
            Diccionario con recomendación de precio
        """
        comparacion = self.comparar_producto(producto_nombre)
        
        if not comparacion or not comparacion['comparaciones']:
            return {'error': 'No hay datos de competencia para recomendar'}
        
        precios_competencia = [c['precio_competidor'] for c in comparacion['comparaciones']]
        precio_actual = comparacion['precio_actual']
        
        # Calcular estadísticas
        precio_min_competencia = min(precios_competencia)
        precio_max_competencia = max(precios_competencia)
        precio_promedio_competencia = sum(precios_competencia) / len(precios_competencia)
        
        # Estrategias de precio
        estrategias = {
            'agresiva': {
                'precio': round(precio_min_competencia * 0.98, 2),
                'descripcion': 'Ser el más barato del mercado',
                'impacto': 'Alto volumen, menor margen'
            },
            'competitiva': {
                'precio': round(precio_promedio_competencia * 0.99, 2),
                'descripcion': 'Precio promedio del mercado',
                'impacto': 'Equilibrio volumen-margen'
            },
            'premium': {
                'precio': round(precio_promedio_competencia * 1.05, 2),
                'descripcion': 'Posicionamiento premium',
                'impacto': 'Mayor margen, menor volumen'
            }
        }
        
        # Calcular margen para cada estrategia (simplificado)
        for estrategia in estrategias.values():
            costo_estimado = estrategia['precio'] * (1 - margen_objetivo)
            estrategia['margen_estimado'] = round(margen_objetivo * 100, 1)
            estrategia['diferencia_vs_actual'] = round(
                ((estrategia['precio'] - precio_actual) / precio_actual) * 100, 2
            )
        
        return {
            'producto': producto_nombre,
            'precio_actual': precio_actual,
            'estadisticas_mercado': {
                'precio_min': round(precio_min_competencia, 2),
                'precio_max': round(precio_max_competencia, 2),
                'precio_promedio': round(precio_promedio_competencia, 2)
            },
            'estrategias_recomendadas': estrategias,
            'recomendacion_fecha': datetime.now().isoformat()
        }


# Ejemplo de uso
if __name__ == "__main__":
    logger.add("logs/comparador.log", rotation="10 MB")
    
    comparador = PriceComparator()
    
    # Generar reporte de competitividad
    reporte = comparador.generar_reporte_competitividad()
    print(f"\n📊 REPORTE DE COMPETITIVIDAD")
    print(f"Índice de Competitividad: {reporte['resumen']['indice_competitividad']}%")
    print(f"Alertas Críticas: {reporte['alertas']['criticas']}")
    print(f"Productos Competitivos: {reporte['alertas']['competitivos']}")
