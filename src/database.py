"""
Gestión de Base de Datos para Monitor de Precios
Sistema de almacenamiento histórico con SQLite y SQLAlchemy
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import func, desc
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import pandas as pd
from loguru import logger
import os

Base = declarative_base()


class Producto(Base):
    """Modelo de productos a monitorear"""
    __tablename__ = 'productos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(255), nullable=False, unique=True)
    categoria = Column(String(100))
    marca = Column(String(100))
    modelo = Column(String(100))
    sku_interno = Column(String(100), unique=True)
    precio_actual = Column(Float)
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime, default=datetime.now)
    fecha_actualizacion = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class PrecioHistorico(Base):
    """Modelo de precios históricos de competidores"""
    __tablename__ = 'precios_historicos'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    producto_nombre = Column(String(255), nullable=False)
    competidor = Column(String(100), nullable=False)
    precio = Column(Float, nullable=False)
    moneda = Column(String(10), default='EUR')
    disponible = Column(Boolean, default=True)
    url = Column(Text)
    timestamp = Column(DateTime, default=datetime.now, index=True)
    
    def to_dict(self) -> Dict:
        """Convierte el objeto a diccionario"""
        return {
            'id': self.id,
            'producto_nombre': self.producto_nombre,
            'competidor': self.competidor,
            'precio': self.precio,
            'moneda': self.moneda,
            'disponible': self.disponible,
            'url': self.url,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


class Alerta(Base):
    """Modelo de alertas generadas"""
    __tablename__ = 'alertas'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    producto_nombre = Column(String(255), nullable=False)
    competidor = Column(String(100), nullable=False)
    tipo_alerta = Column(String(50))  # 'critica', 'advertencia', 'oportunidad'
    precio_nuestro = Column(Float)
    precio_competidor = Column(Float)
    diferencia_porcentual = Column(Float)
    mensaje = Column(Text)
    resuelta = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.now)
    fecha_resolucion = Column(DateTime, nullable=True)


class DatabaseManager:
    """Gestor de base de datos para el monitor de precios"""
    
    def __init__(self, db_path: str = "data/precios_historicos.db"):
        """
        Inicializa el gestor de base de datos
        
        Args:
            db_path: Ruta al archivo de base de datos SQLite
        """
        # Crear directorio si no existe
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        Base.metadata.create_all(self.engine)
        
        self.SessionLocal = sessionmaker(bind=self.engine)
        logger.info(f"Base de datos inicializada en: {db_path}")
    
    def get_session(self) -> Session:
        """Obtiene una nueva sesión de base de datos"""
        return self.SessionLocal()
    
    # =============== GESTIÓN DE PRODUCTOS ===============
    
    def add_producto(self, nombre: str, categoria: str, marca: str = None, 
                     modelo: str = None, sku_interno: str = None, 
                     precio_actual: float = None) -> Producto:
        """
        Agrega un nuevo producto al catálogo
        
        Args:
            nombre: Nombre del producto
            categoria: Categoría del producto
            marca: Marca del producto
            modelo: Modelo del producto
            sku_interno: SKU interno
            precio_actual: Precio actual en nuestra tienda
            
        Returns:
            Objeto Producto creado
        """
        session = self.get_session()
        try:
            producto = Producto(
                nombre=nombre,
                categoria=categoria,
                marca=marca,
                modelo=modelo,
                sku_interno=sku_interno,
                precio_actual=precio_actual
            )
            session.add(producto)
            session.commit()
            logger.info(f"Producto agregado: {nombre}")
            return producto
        except Exception as e:
            session.rollback()
            logger.error(f"Error agregando producto: {e}")
            raise
        finally:
            session.close()
    
    def get_productos_activos(self) -> List[Producto]:
        """Obtiene todos los productos activos"""
        session = self.get_session()
        try:
            productos = session.query(Producto).filter_by(activo=True).all()
            return productos
        finally:
            session.close()
    
    def update_precio_producto(self, producto_nombre: str, nuevo_precio: float):
        """Actualiza el precio actual de un producto"""
        session = self.get_session()
        try:
            producto = session.query(Producto).filter_by(nombre=producto_nombre).first()
            if producto:
                producto.precio_actual = nuevo_precio
                producto.fecha_actualizacion = datetime.now()
                session.commit()
                logger.info(f"Precio actualizado para {producto_nombre}: {nuevo_precio}€")
        except Exception as e:
            session.rollback()
            logger.error(f"Error actualizando precio: {e}")
        finally:
            session.close()
    
    # =============== GESTIÓN DE PRECIOS HISTÓRICOS ===============
    
    def save_precio_historico(self, precio_data: Dict) -> PrecioHistorico:
        """
        Guarda un registro de precio histórico
        
        Args:
            precio_data: Diccionario con datos del precio
                        {'producto': str, 'competidor': str, 'precio': float, 
                         'moneda': str, 'url': str, 'disponible': bool}
        
        Returns:
            Objeto PrecioHistorico creado
        """
        session = self.get_session()
        try:
            precio_hist = PrecioHistorico(
                producto_nombre=precio_data['producto'],
                competidor=precio_data['competidor'],
                precio=precio_data['precio'],
                moneda=precio_data.get('moneda', 'EUR'),
                disponible=precio_data.get('disponible', True),
                url=precio_data.get('url', ''),
                timestamp=datetime.fromisoformat(precio_data.get('timestamp', datetime.now().isoformat()))
            )
            session.add(precio_hist)
            session.commit()
            logger.debug(f"Precio histórico guardado: {precio_data['producto']} - {precio_data['competidor']}")
            return precio_hist
        except Exception as e:
            session.rollback()
            logger.error(f"Error guardando precio histórico: {e}")
            raise
        finally:
            session.close()
    
    def save_multiple_precios(self, precios_list: List[Dict]):
        """Guarda múltiples precios históricos en batch"""
        for precio_data in precios_list:
            self.save_precio_historico(precio_data)
    
    def get_precios_recientes(self, producto_nombre: str, 
                              horas: int = 24) -> List[PrecioHistorico]:
        """
        Obtiene los precios recientes de un producto
        
        Args:
            producto_nombre: Nombre del producto
            horas: Número de horas hacia atrás
            
        Returns:
            Lista de precios históricos
        """
        session = self.get_session()
        try:
            fecha_limite = datetime.now() - timedelta(hours=horas)
            precios = session.query(PrecioHistorico).filter(
                PrecioHistorico.producto_nombre == producto_nombre,
                PrecioHistorico.timestamp >= fecha_limite
            ).order_by(desc(PrecioHistorico.timestamp)).all()
            return precios
        finally:
            session.close()
    
    def get_ultimo_precio_competidor(self, producto_nombre: str, 
                                      competidor: str) -> Optional[PrecioHistorico]:
        """Obtiene el último precio registrado de un competidor para un producto"""
        session = self.get_session()
        try:
            precio = session.query(PrecioHistorico).filter(
                PrecioHistorico.producto_nombre == producto_nombre,
                PrecioHistorico.competidor == competidor
            ).order_by(desc(PrecioHistorico.timestamp)).first()
            return precio
        finally:
            session.close()
    
    def get_historico_dataframe(self, producto_nombre: str = None, 
                                dias: int = 30) -> pd.DataFrame:
        """
        Obtiene el histórico como DataFrame de pandas
        
        Args:
            producto_nombre: Nombre del producto (None para todos)
            dias: Número de días hacia atrás
            
        Returns:
            DataFrame con histórico de precios
        """
        session = self.get_session()
        try:
            fecha_limite = datetime.now() - timedelta(days=dias)
            query = session.query(PrecioHistorico).filter(
                PrecioHistorico.timestamp >= fecha_limite
            )
            
            if producto_nombre:
                query = query.filter(PrecioHistorico.producto_nombre == producto_nombre)
            
            precios = query.all()
            
            data = [p.to_dict() for p in precios]
            df = pd.DataFrame(data)
            
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.sort_values('timestamp')
            
            return df
        finally:
            session.close()
    
    # =============== GESTIÓN DE ALERTAS ===============
    
    def create_alerta(self, producto_nombre: str, competidor: str, 
                      tipo_alerta: str, precio_nuestro: float, 
                      precio_competidor: float, 
                      diferencia_porcentual: float, 
                      mensaje: str) -> Alerta:
        """Crea una nueva alerta"""
        session = self.get_session()
        try:
            alerta = Alerta(
                producto_nombre=producto_nombre,
                competidor=competidor,
                tipo_alerta=tipo_alerta,
                precio_nuestro=precio_nuestro,
                precio_competidor=precio_competidor,
                diferencia_porcentual=diferencia_porcentual,
                mensaje=mensaje
            )
            session.add(alerta)
            session.commit()
            logger.warning(f"Alerta {tipo_alerta}: {mensaje}")
            return alerta
        except Exception as e:
            session.rollback()
            logger.error(f"Error creando alerta: {e}")
            raise
        finally:
            session.close()
    
    def get_alertas_activas(self) -> List[Alerta]:
        """Obtiene todas las alertas no resueltas"""
        session = self.get_session()
        try:
            alertas = session.query(Alerta).filter_by(resuelta=False).order_by(
                desc(Alerta.timestamp)
            ).all()
            return alertas
        finally:
            session.close()
    
    def resolver_alerta(self, alerta_id: int):
        """Marca una alerta como resuelta"""
        session = self.get_session()
        try:
            alerta = session.query(Alerta).filter_by(id=alerta_id).first()
            if alerta:
                alerta.resuelta = True
                alerta.fecha_resolucion = datetime.now()
                session.commit()
                logger.info(f"Alerta {alerta_id} resuelta")
        except Exception as e:
            session.rollback()
            logger.error(f"Error resolviendo alerta: {e}")
        finally:
            session.close()
    
    # =============== ANÁLISIS Y REPORTES ===============
    
    def get_estadisticas_competencia(self) -> Dict:
        """Obtiene estadísticas generales de la competencia"""
        session = self.get_session()
        try:
            # Total de productos monitoreados
            total_productos = session.query(Producto).filter_by(activo=True).count()
            
            # Total de precios registrados (últimas 24h)
            fecha_limite = datetime.now() - timedelta(hours=24)
            total_precios_24h = session.query(PrecioHistorico).filter(
                PrecioHistorico.timestamp >= fecha_limite
            ).count()
            
            # Alertas activas
            alertas_activas = session.query(Alerta).filter_by(resuelta=False).count()
            
            # Alertas críticas
            alertas_criticas = session.query(Alerta).filter_by(
                resuelta=False, tipo_alerta='critica'
            ).count()
            
            return {
                'total_productos_activos': total_productos,
                'precios_registrados_24h': total_precios_24h,
                'alertas_activas': alertas_activas,
                'alertas_criticas': alertas_criticas,
                'ultima_actualizacion': datetime.now().isoformat()
            }
        finally:
            session.close()


# Ejemplo de uso
if __name__ == "__main__":
    logger.add("logs/database.log", rotation="10 MB")
    
    # Inicializar base de datos
    db = DatabaseManager()
    
    # Agregar productos de ejemplo
    db.add_producto(
        nombre="iPhone 15 Pro 256GB",
        categoria="Smartphones",
        marca="Apple",
        modelo="iPhone 15 Pro",
        sku_interno="APL-IP15P-256",
        precio_actual=1199.00
    )
    
    # Ver estadísticas
    stats = db.get_estadisticas_competencia()
    print("Estadísticas:", stats)
