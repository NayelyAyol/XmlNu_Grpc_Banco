from xmlrpc.server import SimpleXMLRPCServer
import os

# Base de datos centralizada en memoria
cuentas = {
    "111": {"titular": "Maria Jose", "saldo": 500.0},
    "222": {"titular": "Carlos Andres", "saldo": 100.0}
}

# --- VALIDACIONES Y OPERACIONES ---

def registrar(numero, titular, saldo_inicial):
    """Valida y registra una nueva cuenta bancaria"""
    if numero in cuentas:
        return "Error: El número de cuenta ya se encuentra registrado."
    if float(saldo_inicial) < 0:
        return "Error: El saldo inicial no puede ser negativo."
        
    cuentas[numero] = {"titular": titular, "saldo": float(saldo_inicial)}
    return f"Éxito: Cuenta de {titular} creada correctamente."

def transaccion(tipo, numero, monto, destino=""):
    """Maneja depósitos, retiros y transferencias con validaciones estrictas"""
    if numero not in cuentas:
        return "Error: La cuenta principal no existe."
    
    monto = float(monto)
    if monto <= 0:
        return "Error: El monto de la operación debe ser mayor a 0."

    if tipo == "deposito":
        cuentas[numero]["saldo"] += monto
        return f"Éxito: Depósito realizado. Nuevo saldo: ${cuentas[numero]['saldo']}"

    elif tipo == "retiro":
        # Validación crítica de fondos
        if cuentas[numero]["saldo"] < monto:
            return f"Error: Fondos insuficientes. Saldo disponible: ${cuentas[numero]['saldo']}"
        cuentas[numero]["saldo"] -= monto
        return f"Éxito: Retiro completado. Nuevo saldo: ${cuentas[numero]['saldo']}"

    elif tipo == "transferencia":
        # Validación de la cuenta que recibe el dinero
        if destino not in cuentas:
            return "Error: La cuenta de destino no existe."
        if cuentas[numero]["saldo"] < monto:
            return f"Error: Fondos insuficientes para transferir. Saldo: ${cuentas[numero]['saldo']}"
            
        # Ejecución de la transferencia
        cuentas[numero]["saldo"] -= monto
        cuentas[destino]["saldo"] += monto
        
        # USO DEL VOLUMEN: Guardamos un log de la transferencia en el almacenamiento persistente
        os.makedirs("/app/reportes", exist_ok=True)
        with open("/app/reportes/auditoria.txt", "a") as f:
            f.write(f"Transferencia de {numero} a {destino} | Monto: ${monto}\n")
            
        return f"Éxito: Se transfirieron ${monto} a la cuenta {destino} con total seguridad."

def eliminar(numero):
    """Elimina una cuenta si existe en el sistema"""
    if numero not in cuentas:
        return "Error: La cuenta que intenta eliminar no existe."
    
    titular = cuentas[numero]["titular"]
    del cuentas[numero] # Borramos del diccionario
    return f"Éxito: La cuenta de {titular} fue dada de baja del sistema bancario."

# --- MÉTODOS EXCLUSIVOS PARA QUE gRPC LEA LOS DATOS ---

def rpc_buscar(numero):
    """Devuelve los datos de una cuenta o un dict vacío si no existe"""
    if numero in cuentas:
        return {
            "encontrado": True,
            "numero": numero,
            "titular": cuentas[numero]["titular"],
            "saldo": cuentas[numero]["saldo"]
        }
    return {"encontrado": False}

def rpc_listar_todas():
    """Retorna todo el diccionario para que gRPC lo formatee"""
    return cuentas

# Inicializamos el servidor XML-RPC en el puerto interno 9000
servidor = SimpleXMLRPCServer(("0.0.0.0", 9000))
servidor.register_function(registrar, "registrar")
servidor.register_function(transaccion, "transaccion")
servidor.register_function(eliminar, "eliminar")
servidor.register_function(rpc_buscar, "rpc_buscar")
servidor.register_function(rpc_listar_todas, "rpc_listar_todas")

print("Servidor Central XML-RPC escuchando peticiones en el puerto 9000...")
servidor.serve_forever()