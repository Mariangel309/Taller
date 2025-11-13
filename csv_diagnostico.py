import csv

def diagnosticar_csv(archivo_csv: str):
    """Diagnostica la estructura del archivo CSV"""
    print("DIAGNOSTICO DEL ARCHIVO CSV")
    print(f"\nArchivo: {archivo_csv}\n")
    
    try:
        with open(archivo_csv, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            columnas = reader.fieldnames
            
            print("COLUMNAS ENCONTRADAS:")
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. '{col}'")
            
            print(f"\nTotal de columnas: {len(columnas)}")
            
            # Lee primeras filas como ejemplo
            print("PRIMERAS 3 FILAS DE EJEMPLO:")
            print("=" * 70)
            
            file.seek(0)
            next(reader)
            
            for i, row in enumerate(reader):
                if i >= 3:
                    break
                print(f"\n--- Fila {i+1} ---")
                for key, value in row.items():
                    if value:
                        print(f"  {key}: {value}")
            
            # Contar total de filas
            file.seek(0)
            total_filas = sum(1 for _ in reader) - 1
            

            print(f"TOTAL DE FILAS (sin header): {total_filas}")
            
            # Sugerir mapeo de columnas
            print("MAPEO SUGERIDO DE COLUMNAS:")
            
            mapeo = {}
            for col in columnas:
                col_lower = col.lower().strip()
                if 'código' in col_lower and 'departamento' in col_lower:
                    mapeo['Código Departamento'] = col
                elif 'nombre' in col_lower and 'departamento' in col_lower:
                    mapeo['Nombre Departamento'] = col
                elif 'código' in col_lower and 'municipio' in col_lower:
                    mapeo['Código Municipio'] = col
                elif 'nombre' in col_lower and 'municipio' in col_lower:
                    mapeo['Nombre Municipio'] = col
                elif 'longitud' in col_lower:
                    mapeo['Longitud'] = col
                elif 'latitud' in col_lower:
                    mapeo['Latitud'] = col
            
            for clave, valor in mapeo.items():
                print(f"  {clave:25s} -> '{valor}'")
            
            print("\nDiagnóstico completado exitosamente!")
            
    except FileNotFoundError:
        print(f"No se encontró el archivo '{archivo_csv}'")
        print("\nAsegúrese de que el archivo esté en el mismo directorio.")
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")

if __name__ == "__main__":
    nombres_posibles = [ #
        'DIVIPOLA-_C_digos_municipios_20250505.csv',
        'DIVIPOLA.csv',
        'divipola.csv',
        'municipios.csv'
    ]
    
    print("Buscando archivo CSV...\n")
    
    import os
    archivos_en_directorio = [f for f in os.listdir('.') if f.endswith('.csv')]
    
    if archivos_en_directorio:
        print(f"Archivos CSV encontrados en el directorio:")
        for f in archivos_en_directorio:
            print(f"  - {f}")
        print()
        
        archivo_a_usar = archivos_en_directorio[0]
        print(f"Usando: {archivo_a_usar}\n")
        diagnosticar_csv(archivo_a_usar)
    else:
        print("No se encontraron archivos CSV en el directorio actual")
        print("\nPor favor, coloca el archivo DIVIPOLA en el mismo directorio :D")