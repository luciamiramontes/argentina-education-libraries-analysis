""" Argentina Education & Public Libraries Analysis

This project integrates educational, demographic, and public library datasets
from Argentina to build a relational model, perform SQL analysis using DuckDB,
and generate visualizations with Pandas and Matplotlib. """

#El codigo se encuentra dividido en 3 secciones principales. La primera parte incluye todo lo que esta relacionado con
#la limpieza de datos, separado por archivo. La segunda parte son las consultas SQL planteadas en el enunciado. Por
#ultimo, al final se encuentra el codigo con el que se armaron los graficos para poder visualizar los datos.

# Importamos las bibliotecas
import pandas as pd
import duckdb as dd
import numpy as np
import matplotlib.pyplot as plt

#%%
# Importamos los datasets que vamos a utilizar en este programa

establecimiento_educativo = pd.read_excel("../data/raw/2022_padron_oficial_establecimientos_educativos.xlsx", header=6, dtype=str)
biblioteca_popular = pd.read_csv("../data/raw/bibliotecas-populares.csv", dtype=str)
poblacion = pd.read_excel("../data/raw/padron_poblacion.xlsX")

#%%============================================================================
#LIMPIEZA DE DATOS
#%%============================================================================

#Establecimientos Educativos

#Nos quedamos solo con las escuelas comunes
establecimiento_educativo = establecimiento_educativo[establecimiento_educativo["Común"]=='1']

#Nos quedamos con nombre, cueanexo, codigo localidad, departamento, primario/sec/jardin
establecimiento_educativo = establecimiento_educativo[["Nombre", "Cueanexo", "Código de localidad", "Departamento", "Nivel inicial - Jardín maternal", "Nivel inicial - Jardín de infantes", "Primario", "Secundario", "Secundario - INET"]]
#%%

#Acomodamos los id_depto de la tabla escuelas para que queden iguales que la tabla bibliotecas
establecimiento_educativo['id_departamento'] = establecimiento_educativo['Código de localidad'].apply(
    lambda x: str(x)[1:5] if str(x).startswith('0') else str(x)[:5])
#%%

#Creamos la tabla "nivel"
niveles = pd.DataFrame()
niveles['id_nivel'] = ['0', '1', '2']
niveles['descripcion'] = ['Jardin', 'Primaria', 'Secundaria']
#%%

#Como Jardin y Secundaria se dividian en dos, creamos una columna con la union
establecimiento_educativo['Jardin'] = ((establecimiento_educativo['Nivel inicial - Jardín maternal'] == '1') | (establecimiento_educativo['Nivel inicial - Jardín de infantes'] == '1')).astype(int)
establecimiento_educativo['Secundaria'] = ((establecimiento_educativo['Secundario'] == '1') | (establecimiento_educativo['Secundario - INET'] == '1')).astype(int)

#Nos quedamos solo con las escuelas con jardin
escuelas_jardin = establecimiento_educativo[establecimiento_educativo['Jardin'] == 1].copy()
escuelas_jardin['id_nivel'] = 0

#Nos quedamos solo con las escuelas con primaria
escuelas_primaria = establecimiento_educativo[establecimiento_educativo['Primario'] == '1'].copy()
escuelas_primaria['id_nivel'] = 1

#Nos quedamos solo con las escuelas con secundaria
escuelas_secundaria = establecimiento_educativo[establecimiento_educativo['Secundaria'] == 1].copy()
escuelas_secundaria['id_nivel'] = 2

#Creamos la tabla ofrece
ofrece = pd.concat([escuelas_jardin, escuelas_primaria, escuelas_secundaria], ignore_index=True)
ofrece = ofrece[['Cueanexo', 'id_nivel']]
#%%

#Ahora terminamos de limpiar la tabla escuelas para quedarnos solo con lo del modelo relacional
establecimiento_educativo = establecimiento_educativo.drop(['Código de localidad', 'Departamento', 'Nivel inicial - Jardín maternal', 'Nivel inicial - Jardín de infantes','Primario', 'Secundario', 'Secundario - INET', 'Jardin', 'Secundaria'], axis = 1)
#%% 
#Departamentos

#Creamos lista de Comunas para asignar id correctamente
comunas = ['Comuna 1','Comuna 2','Comuna 3','Comuna 4','Comuna 5','Comuna 6','Comuna 7','Comuna 8','Comuna 9',
           'Comuna 10','Comuna 11','Comuna 12','Comuna 13','Comuna 14','Comuna 15']

padron_pob_list = [] #Creamos una lista que va a tener un diccionario que van a ser las columnas del DataFrame
area_codigo = None

for _, row in poblacion.iterrows(): #Iteramos por las filas del excel
    fila = row.tolist()

    if isinstance(fila[1], str) and 'AREA #' in fila[1]: #Cuando encontramos una celda con el valor "AREA #" sabemos que es un id_departamento
        partes = fila[1].split('AREA #')
        if len(partes) > 1:
            codigo = partes[1].strip().replace(' ', '') #Tomamos el codigo de area
            if codigo.startswith('0') and len(codigo) == 5: 
                area_codigo = codigo[1:]
            else:
                area_codigo = codigo

            nombre_departamento = fila[2] if len(fila) > 2 else ''
            if nombre_departamento in comunas: #Si es una comuna corregimos su id para que este igual al de Establecimientos educativos
                area_codigo = str(int((int(area_codigo) - 2000) // 7 + 2100))

            padron_pob_list.append({
                'id_departamento': area_codigo,
                'nombre': nombre_departamento,
                'poblacion_jardin': 0,
                'poblacion_primaria': 0,
                'poblacion_secundaria': 0,
                'poblacion_total': 0
            }) #Agregamos la columna

    elif area_codigo is not None:
        if fila[1] in ['Total', 'Edad']:
            continue
        elif fila[1] == "RESUMEN": #Si llegamos a "RESUMEN" es porque se acabaron las tablas
            break

        edad_raw = fila[1] #Tomamos las edades
        casos_raw = fila[2] #Tomamos la cantidad de casos

        if pd.isna(edad_raw) or pd.isna(casos_raw):
            continue

        edad_str = str(edad_raw) 
        casos_str = str(casos_raw).replace(' ', '').replace('.', '').replace(',', '') #Pasamos los numeros a str para
                                                                                #que no queden numeros como 1.000
        if not edad_str.isdigit() or not casos_str.isdigit():
            continue

        edad = int(edad_str) #Los volvemos a poner como enteros
        casos = int(casos_str)

        #Sumamos los casos segun la edad
        idx = None
        for x in padron_pob_list:
            if x['id_departamento'] == area_codigo:
                idx = padron_pob_list.index(x)
                break
        if idx is not None:
            if 2 <= edad <= 5:
                padron_pob_list[idx]['poblacion_jardin'] += casos
            elif 6 <= edad <= 12:
                padron_pob_list[idx]['poblacion_primaria'] += casos
            elif 13 <= edad <= 18:
                padron_pob_list[idx]['poblacion_secundaria'] += casos
            if 0 <= edad <= 125:
                padron_pob_list[idx]['poblacion_total'] += casos 

# Convertimos la lista final en DataFrame
departamento = pd.DataFrame(padron_pob_list)
#%%

#Creamos una funcion que dando el id_depto calcule el id_provincia
def obtener_provincia(depto):
    if len(depto) == 4:
        id_provincia = depto[0]
    else:
        id_provincia = depto[0:2]
    return id_provincia
#%% 

#Agregamos la columna id_provincia para cada id_departamento con la funcion creada
departamento['id_provincia'] = departamento['id_departamento'].apply(obtener_provincia).astype("int64")
departamento['id_departamento'] = departamento['id_departamento'].astype("int64")

#%%

#Biblioteca Popular
#Nos quedamos con las columnas con las que vamos a trabajar
biblioteca_popular = biblioteca_popular[["id_provincia", "id_departamento", "provincia", "departamento", "nombre", "mail", "fecha_fundacion", "nro_conabip"]]
#%%

#Creamos una funcion que dado un mail, extraiga su dominio
def extraer_dominio(mail):
    if not isinstance(mail, str):
        return np.nan

    i = 0
    while i < len(mail) and mail[i] != '@':
        i += 1
    if i == len(mail) - 1:
        return np.nan

    j = i + 1
    while j < len(mail) and mail[j] != '.':
        j += 1
    if j == len(mail):
        return np.nan

    dominio = ''
    for k in range(i+1, j):
        dominio += mail[k]

    return dominio
#%%

#Aplicamos la funcion
biblioteca_popular['mail'] = biblioteca_popular['mail'].apply(extraer_dominio)
#%%

#Pasamos los ids a int para que se les vaya el 0 de adelante
biblioteca_popular['id_departamento'] = biblioteca_popular['id_departamento'].astype("int64")
biblioteca_popular['id_provincia'] = biblioteca_popular['id_provincia'].astype("int64")
#%%

#Agregamos los departamentos de comuna a la tabla

#Nos quedamos solamente con las bibliotecas de CABA
biblio_caba = biblioteca_popular[biblioteca_popular['provincia'] == 'Ciudad Autónoma de Buenos Aires'].copy()

#Calculamos cuántas bibliotecas habria por comuna
cantidad_total = len(biblio_caba)
cant_por_comuna = cantidad_total // 15  
resto = cantidad_total % 15  

#Multiplicamos la lista de comunas por la cantidad de bibliotecas que tendria cada una
comunas_asignadas = comunas * cant_por_comuna + comunas[:resto]

#Cambiamos la columna de nombre de departamento y le ponemos como nombre las comunas con su id
biblio_caba['nombre_departamento'] = comunas_asignadas
biblio_caba['id_departamento'] = [2101 + comunas.index(c) for c in comunas_asignadas]

#Tomamos las bibliotecas que no son de CABA
biblio_resto = biblioteca_popular[biblioteca_popular['provincia'] != 'Ciudad Autónoma de Buenos Aires']

#Concatenamos
biblioteca_popular = pd.concat([biblio_resto, biblio_caba], ignore_index=True)
#%% 

#Creamos la tabla provincias
consulta_provincias = """
                        SELECT DISTINCT id_provincia, provincia FROM biblioteca_popular 
                    """
provincias = dd.sql(consulta_provincias).df()
#%% 

#Cambiamos la provincia de 'Ciudad Autónoma de Buenos Aires' a 'CABA' para que no queden los graficos estirados
provincias['provincia'] = provincias['provincia'].replace('Ciudad Autónoma de Buenos Aires', 'CABA')
#%%

#Nos quedamos solo con las columnas que estan en el modelo relacional
biblioteca_popular = biblioteca_popular.drop(['id_provincia', 'provincia', 'departamento', 'nombre_departamento'], axis = 1)
#%%

#Pasamos todas las tablas a formato .csv
establecimiento_educativo.to_csv("../data/processed/establecimiento_educativo.csv", index=False)
biblioteca_popular.to_csv("../data/processed/biblioteca_popular.csv", index=False)
departamento.to_csv("../data/processed/departamento.csv", index=False)
provincias.to_csv("../data/processed/provincias.csv", index=False)
ofrece.to_csv("../data/processed/ofrece.csv", index=False)
niveles.to_csv("../data/processed/niveles.csv", index=False)
#%%=============================================================================
#CONSULTAS SQL
#%%=============================================================================

#Consulta 1
#Para cada departamento, informar provincia, nombre, cantidad escuelas de cada nivel, cant habitantes por nivel
consulta_provs_y_deptos = """
                    SELECT p.provincia AS Provincia, d.nombre AS Departamento, d.poblacion_jardin AS 'Población Jardin', d.poblacion_primaria AS 'Población Primaria', d.poblacion_secundaria AS 'Población Secundaria', d.id_departamento
                    FROM departamento AS d
                    INNER JOIN provincias AS p
                    ON p.id_provincia = d.id_provincia
                """
provs_y_deptos = dd.sql(consulta_provs_y_deptos).df() #Tomamos las provincias y los departamentos

consulta_cant_ee = """
                    SELECT e.id_departamento, 
                        SUM(CASE WHEN n.descripcion = 'Jardin' THEN 1 ELSE 0 END) AS Jardines,
                        SUM(CASE WHEN n.descripcion = 'Primaria' THEN 1 ELSE 0 END) AS Primarias,
                        SUM(CASE WHEN n.descripcion = 'Secundaria' THEN 1 ELSE 0 END) AS Secundarios,
                    FROM establecimiento_educativo AS e
                    INNER JOIN ofrece AS o ON e.cueanexo = o.cueanexo
                    INNER JOIN niveles AS n ON o.id_nivel = n.id_nivel
                    GROUP BY e.id_departamento
                """
cant_ee = dd.sql(consulta_cant_ee).df() #Por departemento sumamos todos los jardines, primarios y secundarios

consulta_1 = """
                SELECT pd.Provincia, pd.Departamento, ce.Jardines, pd."Población Jardin", ce.Primarias, pd."Población Primaria", ce.Secundarios, pd."Población Secundaria"
                FROM provs_y_deptos AS pd
                INNER JOIN cant_ee AS ce
                ON ce.id_departamento = pd.id_departamento
                ORDER BY pd.Provincia ASC, ce.Primarias DESC
            """
ejercicio_1 = dd.sql(consulta_1).df() #Concatenamos las tablas
#%%

#Consulta 2
#Para cada departemento, informar la provincia, departamento y cantidad de bibliotecas populares fundadas desde 1950

consutla_cant_bp = """
            SELECT b.id_departamento,
            SUM(CASE WHEN b.fecha_fundacion IS NOT NULL AND b.fecha_fundacion >= '1950-01-01' THEN 1 ELSE 0 END) AS "Cantidad de BP fundadas desde 1950"
            FROM biblioteca_popular AS b
            GROUP BY b.id_departamento
        """      
cant_bp = dd.sql(consutla_cant_bp).df() #Tomamos el total de bilbiotecas populares fundadas desde 1950 por departamento

consulta_2 = """
                SELECT pd.Provincia, pd.Departamento, cbp."Cantidad de BP fundadas desde 1950"
                FROM provs_y_deptos AS pd
                INNER JOIN cant_bp AS cbp 
                ON pd.id_departamento = cbp.id_departamento
                ORDER BY pd.Provincia ASC, cbp."Cantidad de BP fundadas desde 1950" DESC
            """
ejercicio_2 = dd.sql(consulta_2).df() #Usamos el la tabla de provs y deptos para agregar la provincia y el departamento
#%%

#Consulta 3

#Para cada departamento, indicar provincia, departamento, cantidad de bibliotecas populares, cantidad de escuelas y poblacion total
consulta_totales = """
                    SELECT e.id_departamento,
                        COUNT(DISTINCT e.cueanexo) AS Cant_EE,
                        COUNT(DISTINCT bp.nro_conabip) AS Cant_BP,
                    FROM establecimiento_educativo AS e
                    LEFT OUTER JOIN biblioteca_popular AS bp ON e.id_departamento = bp.id_departamento
                    GROUP BY e.id_departamento
                """
totales = dd.sql(consulta_totales).df() #Primero tomamos la cantidad de bibliotecas populares y establecimientos educaticos por departamento

consulta_3 = """
                SELECT pd.Provincia, pd.Departamento, t.Cant_EE, t.Cant_BP, d.poblacion_total AS Poblacion
                FROM provs_y_deptos AS pd
                INNER JOIN totales AS t ON pd.id_departamento = t.id_departamento
                INNER JOIN departamento AS d ON d.id_departamento = pd.id_departamento
                ORDER BY t.Cant_EE DESC, t.Cant_BP DESC, pd.Provincia ASC, pd.Departamento ASC 
            """
ejercicio_3 = dd.sql(consulta_3).df()
#%%

#Consulta 4

#Para cada departemento, indicar provincia, departamento, que dominio de mail se usa mas 
#No consideramos las bibliotecas populares que no tienen mail cargado, en caso de empate tomamos el primera que aparece
consulta_cant_dominios = """
                      SELECT bp.id_departamento, bp.mail AS dominio, COUNT(*) AS cantidad
                      FROM biblioteca_popular AS bp
                      WHERE mail IS NOT NULL
                      GROUP BY id_departamento, mail
                    """
cant_dominios = dd.sql(consulta_cant_dominios).df() #Calculamos la cantidad de dominios distintos por departamento

consulta_uso_max = """
                SELECT cd.id_departamento, cd.dominio AS "Dominio más frecuente en BP", cd.cantidad
                FROM cant_dominios AS cd
                INNER JOIN (SELECT cd.id_departamento, 
                            MAX(cd.cantidad) AS cant_max
                            FROM cant_dominios AS cd
                            GROUP BY id_departamento) AS max_por_depto
                ON max_por_depto.id_departamento = cd.id_departamento AND max_por_depto.cant_max = cd.cantidad
                """
dom_mas_usado = dd.sql(consulta_uso_max).df() #Nos quedamos con el maximo

consulta_4 = """
            SELECT pd.Provincia, pd.Departamento, dmu."Dominio más frecuente en BP"
            FROM provs_y_deptos AS pd
            INNER JOIN dom_mas_usado AS dmu
            ON dmu.id_departamento = pd.id_departamento
            """
ejercicio_4 = dd.sql(consulta_4).df()
#%%

#Pasamos las consultas a ".csv"
ejercicio_1.to_csv("../outputs/tables/consulta_1.csv", index=False)
ejercicio_2.to_csv("../outputs/tables/consulta_2.csv", index=False)
ejercicio_3.to_csv("../outputs/tables/consulta_3.csv", index=False)
ejercicio_4.to_csv("../outputs/tables/consulta_4.csv", index=False)
#%%
# VISUALIZACION 
#%%

#Grafico 1

cant_bp_por_prov = (ejercicio_3.groupby('Provincia', as_index=False)['Cant_BP'].sum().rename(columns={'Cant_BP': 'Cant_total_BP'}).sort_values('Cant_total_BP', ascending=False))
fig, ax = plt.subplots()

ax.bar(data = cant_bp_por_prov, x = 'Provincia', height = 'Cant_total_BP', color = 'darkorange')

ax.set_title('Cantidad de BP por Provincia')
ax.set_xlabel('Provincia', fontsize='small')
ax.set_ylabel('Cantidad de BP', fontsize='medium')

ax.set_yticks([])
ax.bar_label(ax.containers[0], fontsize=6)

plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig(
    "../outputs/figures/bibliotecas_por_provincia.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()
#%%
#Grafico 2

#Asignamos a variables para claridad
jardin = ejercicio_1[['Población Jardin', 'Jardines']].copy()
primaria = ejercicio_1[['Población Primaria', 'Primarias']].copy()
secundaria = ejercicio_1[['Población Secundaria', 'Secundarios']].copy()

# Creamos el gráfico
plt.figure(figsize=(10, 6))

plt.scatter(jardin['Población Jardin'], jardin['Jardines'], color='green', label='Nivel Inicial (Jardín)', alpha=0.6)
plt.scatter(primaria['Población Primaria'], primaria['Primarias'], color='blue', label='Primaria', alpha=0.6)
plt.scatter(secundaria['Población Secundaria'], secundaria['Secundarios'], color='orange', label='Secundaria', alpha=0.6)

plt.xlabel('Población del grupo etario')
plt.ylabel('Cantidad de EE')
plt.title('Relación entre población y cantidad de EE por nivel educativo')
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig(
    "../outputs/figures/poblacion_vs_escuelas_por_nivel.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()
#%%

#Grafico 3

#Calculamos medianas por provincia
medianas = ejercicio_3.groupby('Provincia')['Cant_EE'].median().sort_values()
provincias_ordenadas = medianas.index.tolist()

#Creamos lista de datos por provincia en ese orden
datos_agrupados = [ejercicio_3[ejercicio_3['Provincia'] == prov]['Cant_EE'] for prov in provincias_ordenadas]

fig, ax = plt.subplots()

#Dibujamos boxplots
ax.boxplot(datos_agrupados, labels=provincias_ordenadas, showfliers=True)

fig.suptitle('')
ax.set_title('Cantidad de EE por departamento para cada provincia')
ax.set_xlabel('Provincia')
ax.set_ylabel('Cantidad de EE')

plt.tight_layout()
plt.savefig(
    "../outputs/figures/distribucion_establecimientos_por_sector.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()
#%%
 
#Grafico 4

#Cálculo de EE y BP cada mil habitantes
relacion = ejercicio_3.copy()

relacion['EE cada mil hab'] = (relacion['Cant_EE'] / relacion['Poblacion']) * 1000
relacion['BP cada mil hab'] = (relacion['Cant_BP'] / relacion['Poblacion']) * 1000

#Gráfico de dispersión
fig, ax = plt.subplots()

ax.scatter(relacion['EE cada mil hab'], relacion['BP cada mil hab'], color='steelblue', alpha=0.7)

ax.set_title('Relación entre EE y BP cada mil habitantes por departamento')
ax.set_xlabel('Establecimientos Educativos cada 1000 habitantes')
ax.set_ylabel('Bibliotecas Populares cada 1000 habitantes')

plt.tight_layout()
plt.savefig(
    "../outputs/figures/relacion_poblacion_establecimientos_bibliotecas.png",
    dpi=300,
    bbox_inches="tight"
)
plt.show()