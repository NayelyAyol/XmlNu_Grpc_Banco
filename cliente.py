import xmlrpc.client
import grpc
import banco_pb2
import banco_pb2_grpc

def menu():
    print("\n" + "="*35)
    print("      BANCO PURAMENTE DISTRIBUIDO    ")
    print("="*35)
    print("[1] Registrar Cuenta (XML-RPC)")
    print("[2] Depositar Dinero (XML-RPC)")
    print("[3] Retirar Dinero (XML-RPC)")
    print("[4] Transferir Fondos (XML-RPC)")
    print("[5] Eliminar Cuenta (XML-RPC)")
    print("[6] Buscar Cuenta y Saldo (gRPC)")
    print("[7] Listar Todo el Catálogo (gRPC)")
    print("[8] Salir")
    print("="*35)
    return input("Seleccione una opción: ")

def ejecutar():
    # Conexión externa a XML-RPC (Puerto actualizado a tu docker-compose)
    cliente_xmlrpc = xmlrpc.client.ServerProxy("http://localhost:6000")
    
    # Conexión externa a gRPC (Puerto actualizado a tu docker-compose)
    canal_grpc = grpc.insecure_channel("localhost:6001")
    stub_banco = banco_pb2_grpc.BancoConsultasStub(canal_grpc)
        
    while True:
        op = menu()
        
        if op == "1":
            print("\n--- REGISTRO BANCARIO ---")
            num = input("Número de Cuenta: ")
            titular = input("Nombre del Titular: ")
            monto = input("Monto de Apertura ($): ")
            
            res = cliente_xmlrpc.registrar(num, titular, monto)
            print(f"\n[Respuesta Servidor]: {res}")
            
        elif op == "2":
            print("\n--- DEPÓSITO ---")
            num = input("Número de Cuenta: ")
            monto = input("Monto a Depositar ($): ")
            
            res = cliente_xmlrpc.transaccion("deposito", num, monto)
            print(f"\n[Respuesta Servidor]: {res}")
            
        elif op == "3":
            print("\n--- RETIRO ---")
            num = input("Número de Cuenta: ")
            monto = input("Monto a Retirar ($): ")
            
            res = cliente_xmlrpc.transaccion("retiro", num, monto)
            print(f"\n[Respuesta Servidor]: {res}")
            
        elif op == "4":
            print("\n--- TRANSFERENCIA ---")
            origen = input("Cuenta Origen: ")
            destino = input("Cuenta Destino: ")
            monto = input("Monto a enviar ($): ")
            
            res = cliente_xmlrpc.transaccion("transferencia", origen, monto, destino)
            print(f"\n[Respuesta Servidor]: {res}")
            
        elif op == "5":
            print("\n--- ELIMINAR CUENTA ---")
            num = input("Ingrese el número de cuenta a dar de baja: ")
            
            res = cliente_xmlrpc.eliminar(num)
            print(f"\n[Respuesta Servidor]: {res}")
            
        elif op == "6":
            print("\n--- BUSCAR CUENTA VÍA gRPC ---")
            num = input("Número de cuenta a buscar: ")
            
            respuesta = stub_banco.BuscarCuenta(banco_pb2.SolicitudCuenta(numero_cuenta=num))
            if respuesta.exito:
                print(f"\n[gRPC]: Cuenta: {respuesta.numero_cuenta} | Titular: {respuesta.titular} | Saldo: ${respuesta.saldo}")
            else:
                print(f"\n[gRPC]: {respuesta.mensaje}")
                
        elif op == "7":
            print("\n--- MOSTRANDO TODAS LAS CUENTAS REGISTRADAS VÍA gRPC ---")
            respuesta = stub_banco.ListarCuentas(banco_pb2.VacioBancario())
            for c in respuesta.cuentas:
                print(f"Cuenta: {c.numero_cuenta} | Titular: {c.titular} | Saldo: ${c.saldo}")
                
        elif op == "8":
            print("\n¡Banca cerrada de manera segura! Suerte en el examen, corazón.")
            break

if __name__ == "__main__":
    ejecutar()