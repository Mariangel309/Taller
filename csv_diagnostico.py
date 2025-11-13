import csv

def diagnosticar_csv(archivo_csv: str):
    """Diagnostica la estructura del archivo CSV"""
    print("=" * 70)
    print("🔍 DIAGNÓSTICO DEL ARCHIVO CSV")
    print("=" * 70)
    print(f"\n📄 Archivo: {archivo_csv}\n")
    
    try:
        with open(archivo_csv, 'r', encoding='utf-8') as file:
            # Leer con DictReader
            reader = csv.DictReader(file)
            
            # Obtener nombres de columnas
            columnas = reader.fieldnames
            
            print("📋 COLUMNAS ENCONTRADAS:")
            print("-" * 70)
            for i, col in enumerate(columnas, 1):
                print(f"  {i}. '{col}'")
            
            print(f"\n📊 Total de columnas: {len(columnas)}")
            
            # Leer primeras filas como ejemplo
            print("\n" + "=" * 70)
            print("📝 PRIMERAS 3 FILAS DE EJEMPLO:")
            print("=" * 70)
            
            file.seek(0)  # Volver al inicio
            next(reader)  # Saltar header
            
            for i, row in enumerate(reader):
                if i >= 3:
                    break
                print(f"\n--- Fila {i+1} ---")
                for key, value in row.items():
                    if value:  # Solo mostrar valores no vacíos
                        print(f"  {key}: {value}")
            
            # Contar total de filas
            file.seek(0)
            total_filas = sum(1 for _ in reader) - 1  # -1 por el header
            
            print("\n" + "=" * 70)
            print(f"📈 TOTAL DE FILAS (sin header): {total_filas}")
            print("=" * 70)
            
            # Sugerir mapeo de columnas
            print("\n" + "=" * 70)
            print("💡 MAPEO SUGERIDO DE COLUMNAS:")
            print("=" * 70)
            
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
            
            print("\n✅ Diagnóstico completado exitosamente!")
            
    except FileNotFoundError:
        print(f"❌ ERROR: No se encontró el archivo '{archivo_csv}'")
        print("\n💡 Asegúrate de que el archivo esté en el mismo directorio.")
    except Exception as e:
        print(f"❌ ERROR: {type(e).__name__}: {e}")

if __name__ == "__main__":
    # Intentar diferentes nombres comunes
    nombres_posibles = [
        'DIVIPOLA-_C_digos_municipios_20250505.csv',
        'DIVIPOLA.csv',
        'divipola.csv',
        'municipios.csv'
    ]
    
    print("🔎 Buscando archivo CSV...\n")
    
    import os
    archivos_en_directorio = [f for f in os.listdir('.') if f.endswith('.csv')]
    
    if archivos_en_directorio:
        print(f"📁 Archivos CSV encontrados en el directorio:")
        for f in archivos_en_directorio:
            print(f"  - {f}")
        print()
        
        # Usar el primer archivo CSV encontrado
        archivo_a_usar = archivos_en_directorio[0]
        print(f"✨ Usando: {archivo_a_usar}\n")
        diagnosticar_csv(archivo_a_usar)
    else:
        print("❌ No se encontraron archivos CSV en el directorio actual")
        print("\n💡 Por favor, coloca el archivo DIVIPOLA en el mismo directorio")