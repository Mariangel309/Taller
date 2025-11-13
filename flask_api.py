from flask import Flask, jsonify, render_template_string
from flask_cors import CORS
import csv
import json
from typing import Optional, List, Dict, Any


class Node:
    def __init__(self, codigo: str, nombre: str, tipo: str, 
                 longitud: Optional[float] = None, latitud: Optional[float] = None):
        self.codigo = codigo
        self.nombre = nombre
        self.tipo = tipo
        self.longitud = longitud
        self.latitud = latitud
        self.sublista = None
        self.next = None
        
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
        if self.is_empty():
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
    
    def find(self, codigo: str) -> Optional[Node]:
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
    def __init__(self):
        self.root = Node('CO', 'Colombia', 'pais')
        self.root.sublista = LinkedList()
    
    def cargar_desde_csv(self, archivo_csv: str):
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
    
    def obtener_departamentos(self) -> List[Dict[str, Any]]:
        return self.root.sublista.to_list()


# Flask
app = Flask(__name__)
CORS(app)

divipola = DivipolaMultilist()
divipola.cargar_desde_csv('divipola.csv')


# HTML con leaflet
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Mapa DIVIPOLA - Colombia</title>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css" />
    <style>
        body { margin: 0; padding: 0; font-family: Arial, sans-serif; }
        #map { height: 100vh; width: 100%; }
        .info-panel {
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 1000;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            max-width: 300px;
        }
        .info-panel h3 { margin: 0 0 10px 0; color: #333; }
        .stats { font-size: 14px; line-height: 1.6; }
        .filter-panel {
            position: absolute;
            top: 10px;
            left: 10px;
            z-index: 1000;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
            max-width: 250px;
        }
        select {
            width: 100%;
            padding: 8px;
            margin: 5px 0;
            border-radius: 4px;
            border: 1px solid #ddd;
        }
        .legend {
            position: absolute;
            bottom: 30px;
            left: 10px;
            z-index: 1000;
            background: white;
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        .legend div {
            margin: 5px 0;
            display: flex;
            align-items: center;
        }
        .legend-color {
            width: 20px;
            height: 20px;
            margin-right: 8px;
            border-radius: 50%;
        }
    </style>
</head>
<body>
    <div id="map"></div>
    
    <div class="info-panel">
        <h3> DIVIPOLA Colombia</h3>
        <div class="stats">
            <strong>Total Departamentos:</strong> <span id="total-depts">0</span><br>
            <strong>Total Municipios:</strong> <span id="total-mpios">0</span><br>
            <strong>Municipios visibles:</strong> <span id="visible-mpios">0</span>
        </div>
    </div>
    
    <div class="filter-panel">
        <h3 style="margin: 0 0 10px 0;"> Filtros</h3>
        <label><strong>Departamento:</strong></label>
        <select id="dept-filter">
            <option value="">Todos los departamentos</option>
        </select>
    </div>
    
    <div class="legend">
        <strong>Leyenda:</strong>
        <div>
            <div class="legend-color" style="background: #3388ff;"></div>
            <span>Municipio</span>
        </div>
    </div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js"></script>
    <script>
        // Inicializar mapa centrado en Colombia
        const map = L.map('map').setView([4.5709, -74.2973], 6);
        
        // Agregar capa de OpenStreetMap
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 18
        }).addTo(map);
        
        // Grupo de marcadores con clustering
        const markers = L.markerClusterGroup({
            chunkedLoading: true,
            maxClusterRadius: 50
        });
        
        let allMunicipios = [];
        let currentMarkers = [];
        
        // Cargar datos desde la API
        fetch('/api/municipios')
            .then(response => response.json())
            .then(data => {
                allMunicipios = data;
                updateStats();
                populateDepartmentFilter();
                displayMunicipios(allMunicipios);
            })
            .catch(error => console.error('Error:', error));
        
        function displayMunicipios(municipios) {
            // Limpiar marcadores anteriores
            markers.clearLayers();
            currentMarkers = [];
            
            municipios.forEach(mpio => {
                if (mpio.coordenadas) {
                    const { latitud, longitud } = mpio.coordenadas;
                    
                    const marker = L.circleMarker([latitud, longitud], {
                        radius: 6,
                        fillColor: '#3388ff',
                        color: '#fff',
                        weight: 2,
                        opacity: 1,
                        fillOpacity: 0.7
                    });
                    
                    marker.bindPopup(`
                        <strong>${mpio.nombre}</strong><br>
                        <em>${mpio.departamento.nombre}</em><br>
                        Código: ${mpio.codigo}<br>
                        Lat: ${latitud.toFixed(4)}, Lon: ${longitud.toFixed(4)}
                    `);
                    
                    markers.addLayer(marker);
                    currentMarkers.push(marker);
                }
            });
            
            map.addLayer(markers);
            document.getElementById('visible-mpios').textContent = municipios.length;
        }
        
        function updateStats() {
            const departamentos = new Set(allMunicipios.map(m => m.departamento.codigo));
            document.getElementById('total-depts').textContent = departamentos.size;
            document.getElementById('total-mpios').textContent = allMunicipios.length;
        }
        
        function populateDepartmentFilter() {
            const deptSelect = document.getElementById('dept-filter');
            const departamentos = {};
            
            allMunicipios.forEach(m => {
                departamentos[m.departamento.codigo] = m.departamento.nombre;
            });
            
            Object.entries(departamentos)
                .sort((a, b) => a[1].localeCompare(b[1]))
                .forEach(([codigo, nombre]) => {
                    const option = document.createElement('option');
                    option.value = codigo;
                    option.textContent = nombre;
                    deptSelect.appendChild(option);
                });
            
            deptSelect.addEventListener('change', (e) => {
                const selectedDept = e.target.value;
                if (selectedDept === '') {
                    displayMunicipios(allMunicipios);
                } else {
                    const filtered = allMunicipios.filter(m => 
                        m.departamento.codigo === selectedDept
                    );
                    displayMunicipios(filtered);
                    
                    // Ajustar zoom al departamento
                    if (filtered.length > 0) {
                        const bounds = L.latLngBounds(
                            filtered.map(m => [m.coordenadas.latitud, m.coordenadas.longitud])
                        );
                        map.fitBounds(bounds, { padding: [50, 50] });
                    }
                }
            });
        }
    </script>
</body>
</html>
'''


# Rutas de la API
@app.route('/')
def index():
#pagina principal con el mapa
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/estructura')
def api_estructura():
    return jsonify(divipola.root.to_dict())


@app.route('/api/departamentos')
def api_departamentos():
    #devuelve la lista por depto
    return jsonify(divipola.obtener_departamentos())


@app.route('/api/municipios')
def api_municipios():
    #devuelve municipios con coordenadas
    return jsonify(divipola.obtener_todos_municipios())


@app.route('/api/departamento/<codigo>')
def api_departamento(codigo):
    #devuelve info de un depto especifico
    dept = divipola.root.sublista.find(codigo)
    if dept:
        return jsonify(dept.to_dict())
    return jsonify({'error': 'Departamento no encontrado'}), 404


@app.route('/api/estadisticas')
def api_estadisticas():
   #devuelve estadisticas de la estructura
    stats = {
        'total_departamentos': divipola.root.sublista.size,
        'total_municipios': 0,
        'municipios_por_departamento': {}
    }
    
    for dept in divipola.root.sublista:
        num_mpios = dept.sublista.size if dept.sublista else 0
        stats['total_municipios'] += num_mpios
        stats['municipios_por_departamento'][dept.nombre] = num_mpios
    
    return jsonify(stats)


if __name__ == '__main__':
    print("API DIVIPOLA: Multilista Jerarquica de Colombia")
    print("\nEndpoints disponibles:")
    print("  • http://localhost:5000/                    - Mapa interactivo")
    print("  • http://localhost:5000/api/estructura      - Estructura completa")
    print("  • http://localhost:5000/api/departamentos   - Lista de departamentos")
    print("  • http://localhost:5000/api/municipios      - Todos los municipios")
    print("  • http://localhost:5000/api/estadisticas    - Estadisticas")
    print("  • http://localhost:5000/api/departamento/<codigo>")
    print("\nIniciando servidor...\n")
    
    app.run(debug=True, port=5000)