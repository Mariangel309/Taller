import csv
import json
from typing import Optional, List, Dict, Any


class Node:
    """Nodo para la multilista jerárquica"""
    def __init__(self, codigo: str, nombre: str, tipo: str, 
                 longitud: Optional[float] = None, latitud: Optional[float] = None):
        self.codigo = codigo
        self.nombre = nombre
        self.tipo = tipo
        self.longitud = longitud
        self.latitud = latitud
        self.sublista = None  # LinkedList de hijos
        self.next = None  # Siguiente nodo en el mismo nivel
        
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'codigo': self.codigo,
            'nombre': self.nombre,
            'tipo': self.tipo,
        }
        
        if self.longitud is not None and self.latitud is not None:
            result['coordenadas'] = {
                'longitud': self.longitud,
                'latitud': self.latitud
            }
        
        if self.sublista and not self.sublista.is_empty():
            result['hijos'] = self.sublista.to_list()
            
        return result


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
    
    def is_empty(self) -> bool:
        return self.head is None
    
    def append(self, node: Node):
        #agrega un nodo al final de la lista
        if self.is_empty():
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
    
    def find(self, codigo: str) -> Optional[Node]:
        #busqueda de nodo
        current = self.head
        while current:
            if current.codigo == codigo:
                return current
            current = current.next
        return None
    
    def to_list(self) -> List[Dict[str, Any]]:
        result = []
        current = self.head
        while current:
            result.append(current.to_dict())
            current = current.next
        return result
    
    def __iter__(self):
        current = self.head
        while current:
            yield current
            current = current.next


class DivipolaMultilist:
    #multilista
    def __init__(self):
        self.root = Node('CO', 'Colombia', 'pais')
        self.root.sublista = LinkedList()
    
    def cargar_desde_csv(self, archivo_csv: str):
        """Carga datos desde el archivo CSV de DIVIPOLA"""
        with open(archivo_csv, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            first_row = next(reader, None)
            if first_row is None:
                return
            
            col_codigo_dept = None
            col_nombre_dept = None
            col_codigo_mpio = None
            col_nombre_mpio = None
            col_longitud = None
            col_latitud = None
            
            for key in first_row.keys():
                key_lower = key.lower().strip()
                if 'código' in key_lower and 'departamento' in key_lower:
                    col_codigo_dept = key
                elif 'nombre' in key_lower and 'departamento' in key_lower:
                    col_nombre_dept = key
                elif 'código' in key_lower and 'municipio' in key_lower:
                    col_codigo_mpio = key
                elif 'nombre' in key_lower and 'municipio' in key_lower:
                    col_nombre_mpio = key
                elif 'longitud' in key_lower:
                    col_longitud = key
                elif 'latitud' in key_lower:
                    col_latitud = key
            
            rows_to_process = [first_row]
            rows_to_process.extend(reader)
            
            for row in rows_to_process:
                try:
                    codigo_dept = row[col_codigo_dept]
                    nombre_dept = row[col_nombre_dept]
                    codigo_mpio = row[col_codigo_mpio]
                    nombre_mpio = row[col_nombre_mpio]
                    
                    try:
                        longitud = float(row[col_longitud].replace(',', '.'))
                        latitud = float(row[col_latitud].replace(',', '.'))
                    except (ValueError, KeyError, AttributeError):
                        longitud = None
                        latitud = None
                except (KeyError, TypeError):
                    continue
                
                dept_node = self.root.sublista.find(codigo_dept)
                if not dept_node:
                    dept_node = Node(codigo_dept, nombre_dept, 'departamento')
                    dept_node.sublista = LinkedList()
                    self.root.sublista.append(dept_node)
                
                mpio_node = Node(codigo_mpio, nombre_mpio, 'municipio', longitud, latitud)
                dept_node.sublista.append(mpio_node)
    
    def to_json(self) -> str:
        return json.dumps(self.root.to_dict(), indent=2, ensure_ascii=False)
    
    def obtener_departamento(self, codigo_dept: str) -> Optional[Node]:
        return self.root.sublista.find(codigo_dept)
    
    def obtener_municipios_departamento(self, codigo_dept: str) -> List[Dict[str, Any]]:
        dept = self.obtener_departamento(codigo_dept)
        if dept and dept.sublista:
            return dept.sublista.to_list()
        return []
    
    def obtener_todos_municipios(self) -> List[Dict[str, Any]]:
        municipios = []
        for dept in self.root.sublista:
            if dept.sublista:
                for mpio in dept.sublista:
                    mpio_dict = mpio.to_dict()
                    mpio_dict['departamento'] = {
                        'codigo': dept.codigo,
                        'nombre': dept.nombre
                    }
                    municipios.append(mpio_dict)
        return municipios
    
    def imprimir_estructura(self, node: Node = None, nivel: int = 0):
        if node is None:
            node = self.root
        
        indent = "  " * nivel
        prefix = "└── " if nivel > 0 else ""
        
        print(f"{indent}{prefix}{node.tipo.capitalize()}: {node.nombre} ({node.codigo})")
        
        if node.sublista and not node.sublista.is_empty():
            for hijo in node.sublista:
                self.imprimir_estructura(hijo, nivel + 1)
    
    def obtener_estadisticas(self) -> Dict[str, int]:
        stats = {
            'total_departamentos': self.root.sublista.size,
            'total_municipios': 0,
            'municipios_por_departamento': {}
        }
        
        for dept in self.root.sublista:
            num_mpios = dept.sublista.size if dept.sublista else 0
            stats['total_municipios'] += num_mpios
            stats['municipios_por_departamento'][dept.nombre] = num_mpios
        
        return stats


#ejemplo de uso
if __name__ == "__main__":
    divipola = DivipolaMultilist()
    
    divipola.cargar_desde_csv('divipola.csv')
    

    print("ESTADISTICAS DIVIPOLA")
    stats = divipola.obtener_estadisticas()
    print(f"Total Departamentos: {stats['total_departamentos']}")
    print(f"Total Municipios: {stats['total_municipios']}")
    print()
    
    #imprime estructura parcial (primeros 3 departamentos)
    print("ESTRUCTURA JERÁRQUICA (muestra)")
    count = 0
    for dept in divipola.root.sublista:
        if count >= 3:
            break
        print(f"\n{dept.nombre} ({dept.codigo})")
        mpio_count = 0
        if dept.sublista:
            for mpio in dept.sublista:
                if mpio_count >= 5:
                    print(f"  ... y {dept.sublista.size - 5} municipios más")
                    break
                print(f"  ├── {mpio.nombre}")
                mpio_count += 1
        count += 1
    
    print("\nEXPORTANDO A JSON")
    with open('divipola_estructura.json', 'w', encoding='utf-8') as f:
        f.write(divipola.to_json())
    print("Archivo 'divipola_estructura.json' creado exitosamente")
    
    print("\nMUNICIPIOS DE CUNDINAMARCA")
    municipios_cund = divipola.obtener_municipios_departamento('25')
    print(f"Total: {len(municipios_cund)} municipios")
    for mpio in municipios_cund[:5]:
        print(f"  - {mpio['nombre']}")
    print(f"  ... y {len(municipios_cund) - 5} municipios más")