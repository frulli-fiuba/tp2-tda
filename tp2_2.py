from collections.abc import Sequence


def main(productos: list[tuple[int, int]], k: int, C: int, a: int) -> tuple[int, list[set[int]]]:
    n = len(productos)
    # calculamos el ratio (v/s) para cada producto
    productos_candidatos = []
    for i, (s, v) in enumerate(productos):
        ratio = (v / s) if s > 0 else float('inf')
        productos_candidatos.append({'idx': i, 's': s, 'v': v, 'ratio': ratio})
    
    # ordenamos por ratio descendente
    productos_candidatos.sort(key=lambda x: x['ratio'], reverse=True)
    contenedores = [
        {
            'espacio_ocupado': 0,
            'ganancia_acumulada': 0,
            'productos_agregados': set()
        } for _ in range(k)
    ]
    # estado global para guardar la mejor solucion encontrada 
    mejor_estado = {
        'ganancia': float('-inf'),
        'distribucion': [set() for _ in range(k)]
    }
        
    def calcular_ganancia_real():
        ganancia_total = 0
        for cont in contenedores: 
            if cont['espacio_ocupado'] > 0: # la penalidad aplica solo si no esta vacio 
                penalidad = a * (C - cont['espacio_ocupado']) 
                ganancia_total += (cont['ganancia_acumulada'] - penalidad) 
        return ganancia_total 
    
    def calcular_cota_superior(i):
        cota = sum(cont['ganancia_acumulada'] for cont in contenedores)
        # espacio total restante 
        espacio_ocupado_total = sum(cont['espacio_ocupado'] for cont in contenedores) 
        espacio_libre_total = (k * C) - espacio_ocupado_total 
        for idx in range(i, n): 
            prod = productos_candidatos[idx] 
            if prod['s'] <= espacio_libre_total:
                cota += prod['v'] 
                espacio_libre_total -= prod['s'] 
            else: 
                if espacio_libre_total > 0: 
                    fraccion = espacio_libre_total / prod ['s']
                    cota += prod['v'] * fraccion 
                    espacio_libre_total = 0 
                break 
        return cota 
    
    def branch_and_bound(i): 
        # caso base 
        if i == n: 
            ganancia_real = calcular_ganancia_real() 
            if ganancia_real > mejor_estado['ganancia']: 
                mejor_estado['ganancia'] = ganancia_real 
                mejor_estado['distribucion'] = [set(cont['productos_agregados']) for cont in contenedores] 
            return 
        # poda por optimalidad 
        cota_superior = calcular_cota_superior(i) 
        if cota_superior <= mejor_estado['ganancia']: 
            return 
        prod_actual = productos_candidatos[i] 
        # rama 1: decidimos NO enviar el producto 
        branch_and_bound(i + 1) 
        # ramas 2 a K+1: intentamos asignar el producto a cad a contenedor 
        for j in range(k): 
            if contenedores[j]['espacio_ocupado'] + prod_actual['s'] <= C:
                contenedores[j]['espacio_ocupado'] += prod_actual['s']
                contenedores[j]['ganancia_acumulada'] += prod_actual['v']
                contenedores[j]['productos_agregados'].add(prod_actual['idx']) 
                branch_and_bound(i + 1) 
                # deshacemos el estado para intentar colocar este mismo producto en el siguiente contenedor 
                contenedores[j]['espacio_ocupado'] -= prod_actual['s'] 
                contenedores[j]['ganancia_acumulada'] -= prod_actual['v']
                contenedores[j]['productos_agregados'].remove(prod_actual['idx'])
        
    branch_and_bound(0) 
    return int(mejor_estado['ganancia']), mejor_estado['distribucion']
