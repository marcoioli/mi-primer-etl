Soy Marco Ioli, estudiante de ingenieria informatica y este es mi primer proyecto personal relacionado a la ingenieria de datos.

El proyecto se llama ETL Simple con Python y es parte de la academia de **Ingenieria de Datos** de Ian Saura.
El dataset utilizado es de un e-commerce, el cual contiene datos reales de una empresa, con mas de 10 
tablas relacionadas, como categorias, marcas, proveedores, productos,
inventario,clientes,promociones,ordenes,pagos y resenias. 

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Pandas](https://img.shields.io/badge/Pandas-ETL-150458)
![Status](https://img.shields.io/badge/Status-Completed-green)

La idea detras del proyecyo es entender mejor el patron ETL y trabajar con un pipeline de datos real,
extrayendo datos, transformandolos y luego cargandolos en distintos formatos.
Mi objetivo era construir un pipeline automatizado que extrajera los datos, los limpiara, calculara métricas de negocio, y los dejara listos para análisis.

Metricas encontradas
 - 5 Clientes que mas gastaron
 - Producto mas vendido
 - Ventas por mes

**CARGA - EXTRACT**

* Lectura dinámica de múltiples archivos CSV crudos (`orders`, `products`, `customers`, etc.) mediante un diccionario de rutas.

La carga se hizo con la funcion extract, que recibio los nombres de cada una de las tablas que se descargaron como .csv y genera un diccionario donde las claves son los nomrbes de cada tabla y los valores son los DataFrames completos con los datos cargados

**TRANSFORMACION**

Primero, analicé las metricas que me pedian y luego, identifiqu que tablas iba a necesitar para hacer los calculos.
Asi que cree clean_df

* **Manejo de Nulos:** Imputación inteligente basada en reglas de negocio.

Para el manejo de nulos, realice una funcion que devuelve un diccionario con las tablas que tienen nulos como claves, y sus valores son las columnas en las que se encuentran esos nulos

A partir de eso la funcion maneja nulos tiene dentro una serie de reglas a seguir en base a los valores nulos identificados

Los nulos que se identificaron son
promotion_id: Se le coloco un 0 en vez de NaN, esta columna simplemente tiene el id de la promocion que tiene un producto determinado, si el id es 0, entonces no tiene una promocion asociada

parent_category_id: Se le coloco un 0 en vez de un NaN, esta columna representa si un producto tiene un producto padre, por ejemplo, pelotas de juguete, 
0 significa que no tienen padre

notes: Se les coloco "Sin notas" en vez de NaN, esta columna tiene dentro notas dadas por los clientes al hacer una orden

Para los id puedo ponerlos en 0, porque se que no existen en ningun otro lado, otra opcion es un valor imposible
Para los valroes ID se tomo la decision de colocarles un 0, porque es imposible que un id que representa una clave (primaria o foranea) sea 0.

Para las notas, que son texto, se tomo la decision de a poner "Sin notas" para no tener un problema luego con los tipos 

Ademas, se tomo la decision de no borrar ninguna de las filas asociadas a estos valroes nulos, ya que si representan algo dentro de el e-commerce

* **Deduplicación:** Eliminación de registros duplicados en órdenes e items.

Para los duplicados, se tomaron las siguientes consideraciones.

Primero se uso la funcion que encuentra filas exactamente iguales, y al no haber encontrado ninguna, pase a pensar estos dos casos.

Que sucede si order_id esta repetido?
En los papeles, order_id no puede estar duplicado porque deberia ser una pk en una base de datos, pero al estar trabajando con un csv los datos pueden haber sufrido modificaciones o no cumplir ciertas reglas que si se cumplen en un modelo de base de datos.

Asi que analice el caso en que dos order_id sean iguales en la tabla orders. Si esto sucede, quiere decir que la misma orden se cargo 2 o mas veces, y como regla decidi quedarme con la utlima actualizacion de la orden ya que si tengo dos estados que vienen en orden cronologico, si el primero dice 'procesando' y el segundo dice 'cancelado', entocnes el pedido fue cancelado y debo quedarme con ese estado . 

El otro caso de manejo de duplicados, es en la tabla order items.
Aqui puede ocurrir que el orderID se repita, porque eso significa que una orden se pidio mas de un item, pero, que sucede si order id y product id se repiten?
Esto no deberia pasar porque para eso esta la columna quantity que deberia aumentar segun la cantidad de productos iguales que se hicieron en una misma orden.
En este caso, tabmbien decidi tomar la ultima aparicion del registro

* **Casteo de Tipos:** Conversión de fechas (`datetime`) y montos (`float`) para su correcta manipulación.

Use la funcion info() de pandas, para analizar los tipos de cada una de las tablas con las que decidi trabajar, y encontre los siguientes errores, que se solucionan en la funcion maneja_tipos.

Tabla Orders:
order_date estaba guardado como string, asi que decidi transformarlo a datetime, ya que eso me facilitaria luego el calculo de ventas por mes

shipping_cost estaba guardado como entero, y al ser un precio, decidi transformalo a float

promotion_id estaba guardado como float, pero al ser un identificador, debe ser un entero, asi que lo transforme

Tabla customers:
birth_date, registration_date y last_login estaban guardados como string, asi que decidi transformarlo a datetime.

Tabla products: 
created_at, updated_at estaban guardados como string, asi que decidi transformarlo a datetime.

* **Lógica de Negocio (Business Logic):** Filtrado de transacciones con status `cancelled` para asegurar la integridad de los reportes financieros.

**Analytics (Generación de Insights):**


 1. * 🏆 **Top 5 Clientes:** Identificación de los clientes con mayor valor monetario (LTV).
    ¿Cuáles son los 5 clientes que más gastaron? 
    Primero aplique un filtro para descartar ordenes canceladas y poder trabajar con ingresos reales. Luego agrupe los datos por cliente calculando cuanto gastó y cuantas veces compró

 2. * 📦 **Producto Estrella:** Algoritmo eficiente para detectar el producto más vendido sin ordenar todo el       dataset.
    ¿Cuál es el producto más vendido (por cantidad)?   
    Se utiliza idxmax y max para extrar directamente el id del producto mas vendido y el maximo. 

 3. * 📈 **Tendencias Mensuales:** Agregación temporal (`YYYY-MM`) para visualizar la evolución de ventas.
    ¿Cómo evolucionaron las ventas mes a mes?

    Primero aplique un filtro para descartar las ordenes canceladas y que las ventas no esten infladas. Transforme la fecha a año-mes y sume los montos totales por cada uno de cada periodo.
    
**Load (Carga):**
Guarde las tablas limpias y los reportes en formato CSV para que cualquiera pueda abrirlo en excel y en PARQUET que es modular y comprimido, lo que es mejor para datasets grandes.

El resultado de todo es un pipeline 100% automatizado que corre en poco tiempo.

Aprendi a explorar los datos antes de transformarlos, a documentar mis decisiones y almacenar en distintos formatos. 

## 🛠️ Tecnologías Utilizadas
* **Python:** Lenguaje principal.
* **Pandas:** Manipulación y agregación de datos en memoria.
* **PyArrow / FastParquet:** Motores para almacenamiento columnar eficiente.
* **OS Module:** Gestión automatizada de directorios de salida.

## 📂 Estructura del Proyecto

```text
├── data/                  # Archivos CSV crudos (fuente)
├── output_csv/            # Resultados en formato CSV
├── output_parquet/        # Resultados optimizados en Parquet
├── main.py                # Script principal del ETL
└── README.md              # Documentación