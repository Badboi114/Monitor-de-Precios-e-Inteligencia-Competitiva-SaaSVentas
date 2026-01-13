"""
Sistema de Alertas Inteligente
Genera y gestiona alertas basadas en comparación de precios
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger
import yaml
from src.database import DatabaseManager


class AlertSystem:
    """Sistema de alertas para cambios de precios críticos"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Inicializa el sistema de alertas
        
        Args:
            config_path: Ruta al archivo de configuración
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)
        
        self.alertas_config = self.config['alertas']
        self.db = DatabaseManager()
        logger.info("AlertSystem inicializado")
    
    def generar_dashboard_data(self) -> Dict:
        """
        Genera datos estructurados para el dashboard de Tableau
        
        Returns:
            Diccionario con datos para visualización
        """
        # Obtener alertas activas
        alertas_activas = self.db.get_alertas_activas()
        
        # Obtener estadísticas
        stats = self.db.get_estadisticas_competencia()
        
        # Preparar datos para Tableau
        alertas_data = []
        for alerta in alertas_activas:
            alertas_data.append({
                'id': alerta.id,
                'producto': alerta.producto_nombre,
                'competidor': alerta.competidor,
                'tipo': alerta.tipo_alerta,
                'precio_nuestro': alerta.precio_nuestro,
                'precio_competidor': alerta.precio_competidor,
                'diferencia_pct': alerta.diferencia_porcentual,
                'diferencia_euros': round(alerta.precio_nuestro - alerta.precio_competidor, 2),
                'mensaje': alerta.mensaje,
                'fecha': alerta.timestamp.isoformat(),
                'urgencia': self._calcular_urgencia(alerta.diferencia_porcentual)
            })
        
        # Crear DataFrame
        df_alertas = pd.DataFrame(alertas_data)
        
        return {
            'alertas': alertas_data,
            'estadisticas': stats,
            'dashboard_data': df_alertas.to_dict('records') if not df_alertas.empty else []
        }
    
    def _calcular_urgencia(self, diferencia_pct: float) -> int:
        """
        Calcula nivel de urgencia (1-5)
        
        Args:
            diferencia_pct: Diferencia porcentual
            
        Returns:
            Nivel de urgencia
        """
        if diferencia_pct >= 20:
            return 5
        elif diferencia_pct >= 15:
            return 4
        elif diferencia_pct >= 10:
            return 3
        elif diferencia_pct >= 5:
            return 2
        else:
            return 1
    
    def exportar_para_tableau(self, output_dir: str = "dashboards/data/") -> Dict[str, str]:
        """
        Exporta datos en formato CSV para Tableau
        
        Args:
            output_dir: Directorio de salida
            
        Returns:
            Diccionario con rutas de archivos generados
        """
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        archivos_generados = {}
        
        # 1. Exportar alertas activas
        alertas_data = self.generar_dashboard_data()
        df_alertas = pd.DataFrame(alertas_data['alertas'])
        
        if not df_alertas.empty:
            archivo_alertas = os.path.join(output_dir, f"alertas_activas_{timestamp}.csv")
            df_alertas.to_csv(archivo_alertas, index=False, encoding='utf-8-sig')
            archivos_generados['alertas'] = archivo_alertas
            logger.info(f"Alertas exportadas: {archivo_alertas}")
        
        # 2. Exportar histórico de precios (últimos 30 días)
        df_historico = self.db.get_historico_dataframe(dias=30)
        
        if not df_historico.empty:
            archivo_historico = os.path.join(output_dir, f"precios_historicos_{timestamp}.csv")
            df_historico.to_csv(archivo_historico, index=False, encoding='utf-8-sig')
            archivos_generados['historico'] = archivo_historico
            logger.info(f"Histórico exportado: {archivo_historico}")
        
        # 3. Exportar resumen de productos
        session = self.db.get_session()
        try:
            from src.database import Producto
            productos = session.query(Producto).filter_by(activo=True).all()
            
            productos_data = []
            for p in productos:
                productos_data.append({
                    'nombre': p.nombre,
                    'categoria': p.categoria,
                    'marca': p.marca,
                    'modelo': p.modelo,
                    'precio_actual': p.precio_actual,
                    'fecha_actualizacion': p.fecha_actualizacion.isoformat() if p.fecha_actualizacion else None
                })
            
            df_productos = pd.DataFrame(productos_data)
            archivo_productos = os.path.join(output_dir, f"catalogo_productos_{timestamp}.csv")
            df_productos.to_csv(archivo_productos, index=False, encoding='utf-8-sig')
            archivos_generados['productos'] = archivo_productos
            logger.info(f"Catálogo exportado: {archivo_productos}")
            
        finally:
            session.close()
        
        # 4. Generar archivo de configuración para Tableau
        config_tableau = {
            'fecha_generacion': timestamp,
            'archivos': archivos_generados,
            'metricas': alertas_data['estadisticas']
        }
        
        import json
        archivo_config = os.path.join(output_dir, f"tableau_config_{timestamp}.json")
        with open(archivo_config, 'w', encoding='utf-8') as f:
            json.dump(config_tableau, f, indent=2, ensure_ascii=False)
        
        archivos_generados['config'] = archivo_config
        
        return archivos_generados
    
    def generar_reporte_texto(self) -> str:
        """
        Genera un reporte de texto legible
        
        Returns:
            String con reporte formateado
        """
        alertas = self.db.get_alertas_activas()
        stats = self.db.get_estadisticas_competencia()
        
        reporte = []
        reporte.append("=" * 80)
        reporte.append("📊 REPORTE DE ALERTAS DE PRECIOS - E-COMMERCE ESPAÑA")
        reporte.append("=" * 80)
        reporte.append(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        reporte.append("")
        
        # Estadísticas generales
        reporte.append("📈 ESTADÍSTICAS GENERALES")
        reporte.append("-" * 80)
        reporte.append(f"Productos activos monitoreados: {stats['total_productos_activos']}")
        reporte.append(f"Precios registrados (últimas 24h): {stats['precios_registrados_24h']}")
        reporte.append(f"Alertas activas: {stats['alertas_activas']}")
        reporte.append(f"Alertas críticas: {stats['alertas_criticas']}")
        reporte.append("")
        
        # Alertas por tipo
        reporte.append("🚨 ALERTAS ACTIVAS")
        reporte.append("-" * 80)
        
        alertas_criticas = [a for a in alertas if a.tipo_alerta == 'critica']
        alertas_advertencia = [a for a in alertas if a.tipo_alerta == 'advertencia']
        
        if alertas_criticas:
            reporte.append("\n⚠️  CRÍTICAS (Acción inmediata requerida):")
            for alerta in alertas_criticas:
                reporte.append(f"\n  • {alerta.producto_nombre}")
                reporte.append(f"    Competidor: {alerta.competidor}")
                reporte.append(f"    Nuestro precio: €{alerta.precio_nuestro:.2f}")
                reporte.append(f"    Precio competidor: €{alerta.precio_competidor:.2f}")
                reporte.append(f"    Diferencia: {alerta.diferencia_porcentual:.2f}% más caro")
                reporte.append(f"    💡 {alerta.mensaje}")
        
        if alertas_advertencia:
            reporte.append("\n\n⚡ ADVERTENCIAS (Revisar y considerar ajuste):")
            for alerta in alertas_advertencia:
                reporte.append(f"\n  • {alerta.producto_nombre}")
                reporte.append(f"    Competidor: {alerta.competidor}")
                reporte.append(f"    Diferencia: {alerta.diferencia_porcentual:.2f}% más caro")
        
        if not alertas:
            reporte.append("✅ No hay alertas activas. Precios competitivos.")
        
        reporte.append("\n" + "=" * 80)
        
        return "\n".join(reporte)
    
    def enviar_reporte_email(self, destinatarios: List[str] = None):
        """
        Envía reporte por email (funcionalidad opcional)
        
        Args:
            destinatarios: Lista de emails destinatarios
        """
        if not self.config['email']['enabled']:
            logger.info("Envío de email deshabilitado en configuración")
            return
        
        # Implementación con SendGrid o SMTP
        logger.info("Funcionalidad de email a implementar según necesidad")
        pass


# Ejemplo de uso
if __name__ == "__main__":
    logger.add("logs/alertas.log", rotation="10 MB")
    
    alert_system = AlertSystem()
    
    # Generar reporte de texto
    reporte = alert_system.generar_reporte_texto()
    print(reporte)
    
    # Exportar para Tableau
    archivos = alert_system.exportar_para_tableau()
    print(f"\n📁 Archivos generados para Tableau:")
    for tipo, archivo in archivos.items():
        print(f"  - {tipo}: {archivo}")
