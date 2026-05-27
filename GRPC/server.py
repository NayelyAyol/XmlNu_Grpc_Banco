import grpc
from concurrent import futures
import xmlrpc.client # Usamos el cliente XML-RPC interno para consultar

# Importamos las clases de nuestro contrato proto
import banco_pb2
import banco_pb2_grpc

class BancoServidor(banco_pb2_grpc.BancoConsultasServicer):
    
    def _conectar_central(self):
        """Función interna para conectarse al contenedor XML-RPC usando su nuevo nombre"""
        # Cambiado de xmlrpc_container a xmlrpc_nucleo para que coincida con tu docker-compose.yml
        return xmlrpc.client.ServerProxy("http://xmlrpc_nucleo:9000")

    def BuscarCuenta(self, request, context):
        print(f"[gRPC] Petición de búsqueda recibida para cuenta: {request.numero_cuenta}")
        
        try:
            db_central = self._conectar_central()
            resultado = db_central.rpc_buscar(request.numero_cuenta)
            
            if resultado["encontrado"]:
                return banco_pb2.RespuestaCuenta(
                    exito=True,
                    mensaje="Cuenta localizada.",
                    numero_cuenta=resultado["numero"],
                    titular=resultado["titular"],
                    saldo=resultado["saldo"]
                )
        except Exception as e:
            return banco_pb2.RespuestaCuenta(exito=False, mensaje=f"Error de red interna: {str(e)}")
            
        return banco_pb2.RespuestaCuenta(exito=False, mensaje="Error: Cuenta inexistente.")

    def ListarCuentas(self, request, context):
        print("[gRPC] Extrayendo lista unificada de saldos...")
        lista_proto = []
        
        try:
            db_central = self._conectar_central()
            todas_las_cuentas = db_central.rpc_listar_todas()
            
            # Convertimos el diccionario recibido de XML-RPC al formato binario de gRPC
            for num, datos in todas_las_cuentas.items():
                cuenta_mapeada = banco_pb2.RespuestaCuenta(
                    exito=True,
                    mensaje="Ok",
                    numero_cuenta=num,
                    titular=datos["titular"],
                    saldo=datos["saldo"]
                )
                lista_proto.append(cuenta_mapeada)
        except Exception as e:
            print(f"Error de interconexión: {e}")
            
        return banco_pb2.RespuestaLista(cuentas=lista_proto)

def iniciar():
    servidor = grpc.server(futures.ThreadPoolExecutor(max_workers=5))
    banco_pb2_grpc.add_BancoConsultasServicer_to_server(BancoServidor(), servidor)
    servidor.add_insecure_port('[::]:5000')
    servidor.start()
    print("Servidor gRPC de consultas levantado en el puerto 5000...")
    servidor.wait_for_termination()

if __name__ == "__main__":
    iniciar()