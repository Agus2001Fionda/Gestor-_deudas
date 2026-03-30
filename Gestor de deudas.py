import sqlite3
from datetime import datetime
from openpyxl import Workbook

conexion = sqlite3.connect("Gestion_deudas.db")

cursor = conexion.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS deudas(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    monto INTEGER,
    descripcion TEXT,
    cuotas_totales INTEGER,
    cuotas_pagadas INTEGER,
    fecha TEXT
)
""")
conexion.commit()

def ver_deudas(cursor):
    cursor.execute("SELECT * FROM deudas")
    resultados = cursor.fetchall()
    
    if not resultados:
        print("\nNo hay deudas para mostrar.")
        return False

    for r in resultados:
        id = r[0]
        monto = r[1]
        descripcion = r[2]
        cuotas_totales = r[3] 
        cuotas_pagadas = r[4]
               
        if cuotas_totales is None:
            estado = "Pago único"
        elif cuotas_pagadas >= cuotas_totales: 
            estado = "Pagada"
        else:
            restantes = cuotas_totales - cuotas_pagadas 
            estado = f"{cuotas_pagadas}/{cuotas_totales} cuotas"
                
        print(f"ID: {id} | ${monto} | {descripcion} | Estado: {estado}")
        
    return True

while True:
    print("\n --- GESTOR DE DEUDAS --- \n")
    print("Opción 1) Añadir deuda.")
    print("Opción 2) Ver lista de deudas.")
    print("Opción 3) Ver detalle total de su deuda.")
    print("Opción 4) Pagar deuda.")
    print("Opción 5) Exportar a hoja Excel")
    print("Opción 6) Salir. \n")
    
    try:
        opcion = int(input("\nIngresar opción: "))
    except:
        print("Ingresar una opción valida")
        continue
    
    if opcion == 1:
        try:
            monto = int(input("Añadir monto de la deuda: "))
        except:
            print("Introducir montos validos")
            continue
        
        tiene_cuotas = input("¿Sacaste en cuotas? (si/no): ").lower()
        
        if tiene_cuotas == "si":
            cuotas_totales = int(input("¿Cuantas cuotas son?: "))
            cuotas_pagadas = 0
        elif tiene_cuotas == "no":
            cuotas_totales = None
            cuotas_pagadas = None
        else:
            print("Opción invalida. Por favor introducir: 'si/no' ") 
            continue
        
        descripcion = input("Descripcion de la compra: ") 
        
        fecha = datetime.now().strftime("%Y-%m-%d")
        
        cursor.execute("INSERT INTO deudas (monto, descripcion, cuotas_totales, cuotas_pagadas, fecha) VALUES (?, ?, ?, ?, ?)", (monto, descripcion, cuotas_totales, cuotas_pagadas, fecha))
        
        conexion.commit()
        
    elif opcion == 2:
        ver_deudas(cursor)
    
    elif opcion == 3:
        
        hay_datos = ver_deudas(cursor)
        
        if not hay_datos:
            continue
        
        try:
            elegir_id = int(input("\n introducir id que desea consultar: "))
        except:
            print("ID invalido")
            continue
        
        cursor.execute("SELECT * FROM deudas WHERE id = ?", (elegir_id,))
        deuda = cursor.fetchone()
        
        if deuda is None:
            print("No exixte deuda con ese ID")
            continue
        
        id = deuda[0]
        monto = deuda[1]
        descripcion = deuda[2]
        cuotas_totales = deuda[3]
        cuotas_pagadas = deuda[4]
        fecha = deuda[5]
        
        print("\n --- DETALLE DE LA DEUDA --- \n")
        print(f"Descripcion: {descripcion}")
        print(f"Monto total: ${monto}")
        
        if fecha:
            print(f"Fecha: {fecha}")
        
        if cuotas_totales is None:
            print("Tipo: Pago único")
            print(f"Restante a pagar: ${monto}")
        else:
            valor_cuota = monto / cuotas_totales
            cuotas_restantes = cuotas_totales - cuotas_pagadas
            dinero_restante = valor_cuota * cuotas_restantes
        
            if cuotas_pagadas >= cuotas_totales:
                print("Estado: Pagada")
            else:
                print(f"Estado: En proceso")    
                print(f"Pagaste: {cuotas_pagadas}/{cuotas_totales} cuotas")
                print(f"valor por cuota: ${round(valor_cuota, 2)}")
                print(f"Cuotas restantes: {cuotas_restantes}")
                print(f"Restante a pagar: ${round(dinero_restante)}")
        
            if fecha:
                fecha_obj = datetime.strptime(fecha, "%Y-%m-%d")
                hoy = datetime.now()
                dias = (hoy - fecha_obj).days
                
                print(f"Dias desde que cargaste la deuda: {dias}")
    
    elif opcion == 4:
        
        hay_datos = ver_deudas(cursor)
        if not hay_datos:
            continue
        
        while True:
            try:
                elegir_id = int(input("\nIntroducir id a pagar: "))
            except:
                print("Id invalido")
                continue
            
            cursor.execute("SELECT * FROM deudas WHERE id = ?", (elegir_id,))
            deuda = cursor.fetchone()
            
            if deuda is None:
                print("No existe deuda con ese ID")
                continue
            
            id = deuda[0]
            monto = deuda[1]
            descripcion = deuda[2]
            cuotas_totales = deuda[3]
            cuotas_pagadas = deuda[4]
            fecha = deuda[5]
            
            if cuotas_totales is None:
                confirmar = input(f"¿Desea pagar el total de ${monto} de este pago unico? (si/no): ").lower()
                if confirmar == "si":
                    cursor.execute("DELETE FROM deudas WHERE id = ?", (elegir_id,))
                    conexion.commit()
                    print("Pago realizado con exito")
                else:
                    print("Pago cancelado.")
            else:
                if cuotas_pagadas < cuotas_totales:
                    confirmar = input("¿Deseas pagar una cuota de esta deuda? (si/no): ").lower()
                    if confirmar == "si":
                        nuevas_cuotas = cuotas_pagadas + 1
                        cursor.execute("UPDATE deudas SET cuotas_pagadas = ? WHERE id = ?", (nuevas_cuotas, elegir_id))
                        conexion.commit()
                        print(f"\nPago realizado. \nEstado: {nuevas_cuotas}/{cuotas_totales} cuotas. \n")
                        if nuevas_cuotas == cuotas_totales:
                            print("[ --- Pago saldado en su totalidad --- ]. \n")
                            cursor.execute("DELETE FROM deudas WHERE id = ?", (elegir_id,))
                            conexion.commit()
                            
            
            while True:
                ver_deudas(cursor)
                seguir = input("\n¿Desea pagar otra deuda? (si/no): ").lower()
                if seguir == "si" or seguir == "no":
                    break
                else:
                    print("Respuesta incorrecta. Introducir: Si o No.")
            if seguir == "si":
                continue
            else:
                break
                    
                    
    elif opcion == 5:
        cursor.execute("SELECT * FROM deudas")
        datos = cursor.fetchall()
        
        if not datos:
            print("No hay datos para exportar")
            continue
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Deudas"
        
        ws.append(["ID", "Monto", "Descripción", "Estado", "Cuotas Totales", "Cuotas Pagadas", "Fecha"])
        
        for r in datos:
            id = r[0]
            monto = r[1]
            descripcion = r[2]
            cuotas_totales = r[3]
            cuotas_pagadas = r[4]
            fecha = r[5]
            
        if cuotas_totales is None:
            estado = "Pago unico"
        elif cuotas_pagadas >= cuotas_totales:
            estado = "Pagada"
        else:
            estado = f"{cuotas_pagadas/cuotas_totales}"
            
        ws.append([
            id,
            monto,
            descripcion,
            estado,
            cuotas_totales,
            cuotas_pagadas,
            fecha
        ])    
        
        wb.save("Deudas.xlsx")    
        wb.save("C:/Users/Agustin/OneDrive/Escritorio/Deudas.xlsx")
        
        print("Archivo Excel exportado correctamente")
        
    else: 
        conexion.close()       
        print("--- Saliendo del sistema ---")
    