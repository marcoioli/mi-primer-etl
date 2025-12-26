import pandas as pd 
import os #para carpeta de salida


def extract(nombres_tablas):
    mis_datos = {} 
    for nombre in nombres_tablas:
        ruta = f"data/ecommerce_{nombre}.csv"
        mis_datos[nombre] = pd.read_csv(ruta) 
        
    return mis_datos #devuelvo un dicionario

def muestra_info(df):
    print("Archivos encontrados en data/: ")
    for nombre, df in df.items():
        print(f"- eccommerce_{nombre}.csv")
        print(f"{nombre}: {len(df)} filas, {len(df.columns)} columnas ")
        print(df.info())


def busca_duplicados(df):
    for nombre,df in df.items():
        print(f"Visualizando df {nombre}")
        cantidad = df.duplicated().sum() #cuenta los boolean que sean true
        if cantidad > 0:
            print(f"{nombre}: {cantidad} filas totalmente duplicadas.")
        else:
            print("No hay filas iguales")

def transforma(df,necesarias):
    clean_df = {}

    #paso los df necesarios a un clean_df
    for nombre in necesarias:
        if nombre in df:
            clean_df[nombre] = df[nombre]
    
    return clean_df

def columnas_con_nulos(df):
    """
    Devuelve un diccionario con las tablas y sus columnas que tienen nulos
    """

    reporte = {}
    for nombre,df in df.items():
        cols_con_nulos = df.columns[df.isnull().any()].tolist()
        
        if cols_con_nulos:
            reporte[nombre] = cols_con_nulos
            
    return reporte

def maneja_nulos(clean_df,reporte):

    reglas = {
        'promotion_id' : 0,
        'parent_category_id' : 0,
        'notes': "Sin notas",
    }

    for tabla,columnas in reporte.items(): 
        if tabla in clean_df:
            df_act = clean_df[tabla]

            for c in columnas:
                if c in reglas:
                    df_act[c] = df_act[c].fillna(reglas[c]) #actualizo el nulo con el valro de la regla
                else:
                    print("SE ENCONTRO UN NULO SIN UNA REGLA DEFINIDA")

            clean_df[tabla] = df_act

    return clean_df

    
def limpia_duplicados(clean_df):
    
    if 'orders' in clean_df:
        df_orders = clean_df['orders']

        duplicados = df_orders.duplicated(subset=['order_id'], keep=False).sum()
        #cuento si hay duplicados
        if duplicados > 0:
            clean_df['orders'] = df_orders.drop_duplicates(subset=['order_id'], keep='last')
            #elimino los duplicados y me quedo con el ultimo

    if 'order_items' in clean_df:
        df_orderitems = clean_df['order_items']
        subsetoi = ["order_id","product_id"]
        duplicados = df_orderitems.duplicated(subset=subsetoi,keep=False).sum()

        if duplicados > 0:
            clean_df['order_items'] = df_orderitems.drop_duplicates(subset = subsetoi, keep='last')

    return clean_df


def maneja_tipos(clean_df):

    if 'orders' in clean_df:
        df = clean_df['orders']

        df['order_date'] = pd.to_datetime(df['order_date'],errors='coerce')
        df['shipping_cost'] = df['shipping_cost'].astype(float)
        df['promotion_id'] = df['promotion_id'].astype(int)
        print(df.dtypes)
        clean_df['orders'] = df
    
    if 'customers' in clean_df:
        df = clean_df['customers']
        
        df['birth_date'] = pd.to_datetime(df['birth_date'],errors='coerce')
        df['registration_date'] = pd.to_datetime(df['registration_date'],errors='coerce')
        df['last_login'] = pd.to_datetime(df['last_login'],errors='coerce')
        print(df.dtypes)
        clean_df['customers'] = df
    
    if 'products' in clean_df:
        df = clean_df['products']
        df['created_at'] = pd.to_datetime(df['created_at'],errors='coerce')
        df['updated_at'] = pd.to_datetime(df['updated_at'],errors='coerce')
        print(df.dtypes)
        clean_df['products'] = df

    return clean_df

def clientes_mas_gastaron(clean_df):

    df = clean_df['orders']

    if 'status' in df.columns:
        ventas_validas = df[df['status'] != 'cancelado'].copy()

    top = ventas_validas.groupby('customer_id').agg({
        'total_amount': 'sum',
        'order_id': 'count'
    })

    top = top.rename(columns={
        'total_amount': 'total_gastado',
        'order_id':'cantidad_ordenes'
    })

    top5 = top.sort_values(by='total_gastado',ascending = False).head(5)
    print(top5)
    return top5

def prod_mas_vendido(clean_df):
    df = clean_df['order_items']

    ventas_x_producto = df.groupby('product_id')['quantity'].sum()
    id = ventas_x_producto.idxmax()
    cantidad = ventas_x_producto.max()

    print(f"Producto mas vendido: ID {id} ({cantidad} unidades)")

def ventas_por_mes(clean_df):
    df = clean_df['orders'] #para no cambiarl os formatos del df original

    if 'status' in df.columns:
        ventas_validas = df[df['status'] != 'cancelado'].copy()
        #creo un sub df que solo tiene las ordenes que no fueron canceladas

    ventas_validas['mes'] = ventas_validas['order_date'].dt.to_period('M')
    # agrupo por mes y sumamos el total
    resultado = ventas_validas.groupby('mes')['total_amount'].sum().reset_index()

    print(resultado)
    return resultado

def loadCSV(clean_df, reportes):
    """
    Guarda los dataframes limpios y los reportes en archivos CSV.
    """
    carpeta = "output_etl"
    if not os.path.exists(carpeta):
        os.makedirs(carpeta)

    # guardo las tablas limpias
    for nombre, df in clean_df.items():
        ruta = f"{carpeta}/clean_{nombre}.csv"
        # index=False para que no se guarde el indice de pandas como columna
        df.to_csv(ruta, index=False) 

    #guardar los reportes
    for nombre_reporte, df_reporte in reportes.items():
        ruta = f"{carpeta}/reporte_{nombre_reporte}.csv"
        df_reporte.to_csv(ruta, index=False)


def load_parquet(clean_df, reportes):
    folder = "output_parquet"
    if not os.path.exists(folder):
        os.makedirs(folder)

    for nombre, df in clean_df.items():
        ruta = f"{folder}/clean_{nombre}.parquet"
        # index=False evita guardar el índice numérico
        df.to_parquet(ruta, index=False) 

    for nombre, df in reportes.items():
        ruta = f"{folder}/reporte_{nombre}.parquet"
        df.to_parquet(ruta, index=False)
    
if __name__ == "__main__":
    
    nombres_tablas = [
    'brands', 'categories', 'customers', 'inventory', 'order_items', 
    'orders', 'products', 'promotions', 'reviews', 'suppliers', 'warehouses']
    #extract
    df = extract(nombres_tablas)
    print("-"*50)


    necesarias = ['orders','customers','products','order_items']
    clean_df = transforma(df,necesarias)

    mapa_nulos = columnas_con_nulos(clean_df)
    print("Imprimiendo mapa de nulos")
    print(mapa_nulos)
    clean_df = maneja_nulos(clean_df, mapa_nulos)

    clean_df = limpia_duplicados(clean_df)

    clean_df = maneja_tipos(clean_df)

    top5 = clientes_mas_gastaron(clean_df)
    print()
    prod_mas_vendido(clean_df)
    print()
    porMes = ventas_por_mes(clean_df)

    mi_reporte = {
        'top_5_clientes':top5,
        'ventas_por_mes':porMes
    }

    loadCSV(clean_df,mi_reporte)
    load_parquet(clean_df, mi_reporte)

    
