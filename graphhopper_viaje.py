import requests

API_KEY = "cf3450a1-5feb-43bf-856c-ffbb8e3b400b"
BASE_URL = "https://graphhopper.com/api/1/route"
CONSUMO_L_POR_KM = 0.08

def obtener_coordenadas(ciudad):
    url = "https://graphhopper.com/api/1/geocode"
    params = {"q": ciudad + ", Chile", "limit": 1, "key": API_KEY}
    response = requests.get(url, params=params)
    data = response.json()
    if not data.get("hits"):
        print(f"  No se encontro: {ciudad}")
        return None
    hit = data["hits"][0]
    return hit["point"]["lat"], hit["point"]["lng"]

def calcular_ruta(origen, destino):
    coords_origen = obtener_coordenadas(origen)
    coords_destino = obtener_coordenadas(destino)
    if not coords_origen or not coords_destino:
        return None
    params = {
        "point": [f"{coords_origen[0]},{coords_origen[1]}", f"{coords_destino[0]},{coords_destino[1]}"],
        "vehicle": "car", "locale": "es", "instructions": True, "key": API_KEY
    }
    response = requests.get(BASE_URL, params=params)
    data = response.json()
    if "paths" not in data:
        return None
    path = data["paths"][0]
    distancia_km = path["distance"] / 1000
    duracion_s = path["time"] / 1000
    horas = int(duracion_s // 3600)
    minutos = int((duracion_s % 3600) // 60)
    segundos = int(duracion_s % 60)
    combustible = distancia_km * CONSUMO_L_POR_KM
    return {"distancia_km": distancia_km, "horas": horas, "minutos": minutos,
            "segundos": segundos, "combustible": combustible,
            "instrucciones": path.get("instructions", [])}

def imprimir_narrativa(instrucciones):
    print("\n  Narrativa del viaje:")
    print("  " + "-" * 40)
    for paso in instrucciones:
        texto = paso.get("text", "")
        dist = paso.get("distance", 0)
        if texto:
            print(f"  - {texto} ({dist:.2f} m)")
    print("  " + "-" * 40)

def main():
    print("=" * 50)
    print("   CALCULADORA DE RUTAS - GraphHopper")
    print("=" * 50)
    print("\nRuta de demostracion: Santiago -> Ovalle")
    r = calcular_ruta("Santiago", "Ovalle")
    if r:
        print(f"  Distancia  : {r['distancia_km']:.2f} km")
        print(f"  Duracion   : {r['horas']} h {r['minutos']} min {r['segundos']} seg")
        print(f"  Combustible: {r['combustible']:.2f} litros")
        imprimir_narrativa(r["instrucciones"])
    print("\nIngresa tus ciudades (escribe 'q' para salir)")
    while True:
        origen = input("\n  Ciudad de Origen  : ").strip()
        if origen.lower() == "q":
            print("\n  Programa finalizado.")
            break
        destino = input("  Ciudad de Destino : ").strip()
        if destino.lower() == "q":
            print("\n  Programa finalizado.")
            break
        r = calcular_ruta(origen, destino)
        if r:
            print(f"  Distancia  : {r['distancia_km']:.2f} km")
            print(f"  Duracion   : {r['horas']} h {r['minutos']} min {r['segundos']} seg")
            print(f"  Combustible: {r['combustible']:.2f} litros")
            imprimir_narrativa(r["instrucciones"])

if __name__ == "__main__":
    main()
EOF