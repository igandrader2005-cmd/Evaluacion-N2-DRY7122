import requests

# =============================================
# CONFIGURACIÓN - Reemplaza con tu token real
# =============================================
API_KEY = "eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjdkNGFiNWQ2Y2E5ZTRmZDBiYjMyYmJjZTNlMTRkYzViIiwiaCI6Im11cm11cjY0In0="  # Token de openrouteservice.org

# URLs de la API
GEOCODE_URL = "https://api.openrouteservice.org/geocode/search"
ROUTE_URL   = "https://api.openrouteservice.org/v2/directions/driving-car"

# Consumo promedio de un auto (litros cada 100 km)
CONSUMO_LITROS_POR_100KM = 8.0


def geocodificar(ciudad):
    """Convierte el nombre de una ciudad en coordenadas [lon, lat]."""
    headers = {"Authorization": API_KEY}
    params  = {"text": f"{ciudad}, Chile", "size": 1}
    r = requests.get(GEOCODE_URL, headers=headers, params=params)
    if r.status_code != 200 or not r.json().get("features"):
        return None
    coords = r.json()["features"][0]["geometry"]["coordinates"]  # [lon, lat]
    return coords


def obtener_ruta(origen, destino):
    """Llama a la API y retorna los datos de la ruta entre dos ciudades."""
    coords_origen  = geocodificar(origen)
    coords_destino = geocodificar(destino)

    if not coords_origen:
        print(f"  No se encontró la ciudad: {origen}")
        return None
    if not coords_destino:
        print(f"  No se encontró la ciudad: {destino}")
        return None

    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json"
    }
    body = {
        "coordinates": [coords_origen, coords_destino],
        "language": "es",
        "instructions": True,
        "units": "km"
    }

    r = requests.post(ROUTE_URL, headers=headers, json=body)
    if r.status_code != 200:
        print(f"  Error al calcular la ruta: {r.status_code} - {r.text}")
        return None

    return r.json()


def mostrar_resultado(data, origen, destino):
    """Extrae y muestra distancia, duración, combustible y narrativa."""
    summary  = data["routes"][0]["summary"]
    segments = data["routes"][0]["segments"]

    # --- Distancia ---
    distancia_km = summary["distance"]  # ya viene en km

    # --- Duración ---
    tiempo_seg = summary["duration"]
    horas      = int(tiempo_seg // 3600)
    minutos    = int((tiempo_seg % 3600) // 60)
    segundos   = int(tiempo_seg % 60)

    # --- Combustible ---
    combustible = (distancia_km / 100) * CONSUMO_LITROS_POR_100KM

    # --- Narrativa ---
    pasos = []
    for seg in segments:
        for step in seg.get("steps", []):
            instruccion = step.get("instruction", "")
            if instruccion:
                pasos.append(instruccion)

    # =============================================
    # SALIDA EN PANTALLA
    # =============================================
    print("\n" + "=" * 58)
    print(f"  RUTA: {origen.upper()} → {destino.upper()}")
    print("=" * 58)
    print(f"  Distancia   : {distancia_km:.2f} km")
    print(f"  Duración    : {horas} hrs {minutos} min {segundos} seg")
    print(f"  Combustible : {combustible:.2f} litros")
    print("-" * 58)
    print("  NARRATIVA DEL VIAJE:")
    for i, paso in enumerate(pasos, 1):
        print(f"   {i}. {paso}")
    print("=" * 58)


def main():
    print("=" * 58)
    print("   CALCULADORA DE RUTAS - OpenRouteService API")
    print("   Asignatura: DRY7122")
    print("=" * 58)

    # -----------------------------------------------
    # Primero: ruta fija Santiago → Ovalle
    # -----------------------------------------------
    print("\n[+] Calculando ruta predeterminada: Santiago → Ovalle...")
    data = obtener_ruta("Santiago", "Ovalle")
    if data:
        mostrar_resultado(data, "Santiago", "Ovalle")

    # -----------------------------------------------
    # Luego: ruta personalizada con input del usuario
    # -----------------------------------------------
    print("\n" + "-" * 58)
    print("  Ingresa tus propias ciudades (escribe 'q' para salir)")
    print("-" * 58)

    while True:
        origen = input("\n  Ciudad de Origen  : ").strip()
        if origen.lower() == "q":
            print("\n  Saliendo del programa. ¡Hasta pronto!\n")
            break

        destino = input("  Ciudad de Destino : ").strip()
        if destino.lower() == "q":
            print("\n  Saliendo del programa. ¡Hasta pronto!\n")
            break

        if not origen or not destino:
            print("  Por favor ingresa ambas ciudades.")
            continue

        print(f"\n[+] Calculando ruta de {origen} a {destino}...")
        data = obtener_ruta(origen, destino)
        if data:
            mostrar_resultado(data, origen, destino)


if __name__ == "__main__":
    main()