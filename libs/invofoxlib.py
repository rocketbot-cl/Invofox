'''
    Invofox API Requests
'''

import os
import requests

DEFAULT_CONNECT_TIMEOUT = 30.0   # seconds to establish the connection
DEFAULT_TIMEOUT = 60.0          # seconds to wait for GET responses

POST = "POST"
GET = "GET"

def request(method, url, timeout, **kwargs):
    try:
        return requests.request(method, url, timeout=timeout, **kwargs)
    except requests.exceptions.ConnectTimeout:
        raise Exception(f"Could not connect to Invofox within {timeout} seconds.")
    except requests.exceptions.ReadTimeout:
        raise Exception(f"Invofox did not respond within {timeout} seconds.")
    except requests.exceptions.ConnectionError as e:
        raise Exception(f"Connection error with Invofox: {e}")

class invofox_auth: #pylint: disable=invalid-name
    '''
        Clase Invofox
    '''
    def __init__(self, api_key, timeout=DEFAULT_CONNECT_TIMEOUT):
        self.api_key = api_key
        self.url = "https://prod.kinequo.com/backends/midas/"
        self.valid = None
        self.getValid(timeout=timeout)

    def getValid(self, timeout=DEFAULT_CONNECT_TIMEOUT):
        '''
            Metodo para validar la API Key
        '''
        try:
            url = self.url
            headers = {
                "x-api-key": self.api_key
            }
            r = request(method=GET, url=url, timeout=timeout, headers=headers)

            if r.status_code == 200:
                self.valid = True
            else:
                self.valid = False

        except Exception as exc:
            raise exc



    def upload_documents(self,
                         path_file=None,
                         path_folder=None,
                         type_document=None,
                         id_company=None,
                         id_load_batch=None,
                         close_batch=None,
                         additional_data=None,
                         timeout=DEFAULT_TIMEOUT):
        '''
            Metodo para subir documentos
        '''
        try:
            url = self.url + "documents/bulk"

            if path_folder:
                file_paths = [file_name for file_name in os.listdir(path_folder) if os.path.isfile(os.path.join(path_folder, file_name))]
            elif path_file:
                file_paths = [path_file]
            else:
                file_paths = None
            ext_to_mime = {
                'jpeg': 'image/jpeg',
                'jpg': 'image/jpg',
                'png': 'image/png',
                'tiff': 'image/tiff',
                'gif': 'image/gif',
                'pdf': 'application/pdf',
                'zip': 'application/x-zip-compressed'
            }

            mimes = []

            if file_paths is not None:
                for file_path in file_paths:
                    _, file_extension = os.path.splitext(file_path)
                    mime = ext_to_mime.get(file_extension[1:], None)
                    if mime is None:
                        print(f"No se ha podido determinar el tipo mime del archivo {file_path}. Por favor verifique la extensión del archivo.")
                    else:
                        mimes.append(mime)

                if path_folder:
                    files = [('files', (file_path, open(os.path.join(path_folder, file_path), 'rb'), mime)) for file_path, mime in zip(file_paths, mimes)]
                elif path_file:
                    files = [('files', (file_path, open(file_path, 'rb'), mime)) for file_path, mime in zip(file_paths, mimes)]
            else:
                files = []

            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key,
            }

            payload = {
                "type": type_document
            }

            if id_company:
                payload["company"] = id_company
            if id_load_batch:
                payload["loadBatch"] = id_load_batch
            if close_batch:
                payload["closeBatch"] = 'true'
            if additional_data:
                payload["clientData"] = additional_data

            if files != []:
                r = request(method=POST, url=url, headers=headers, files=files, data=payload, timeout=timeout)
            else:
                r = request(method=POST, url=url, headers=headers, data=payload, timeout=timeout)

            j = r.json()

            return j

        except Exception as exc:
            raise exc

    def get_documents(self,
                      skip=None,
                      limit=None,
                      type_document=None,
                      public_state=None,
                      id_company=None,
                      timeout=DEFAULT_TIMEOUT
                      ):
        '''
            Metodo para obtener documentos
        '''
        try:
            url = self.url + "documents"

            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key,
            }

            payload = {}

            if skip:
                payload["skip"] = skip
            if limit:
                payload["limit"] = limit
            if type_document:
                payload["type"] = type_document
            if public_state:
                if public_state != 'all':
                    payload["publicState"] = public_state
            if id_company:
                payload["company"] = id_company

            if payload:
                r = request(method=GET, url=url, timeout=timeout, headers=headers, params=payload)
            else:
                r = request(method=GET, url=url, timeout=timeout, headers=headers)


            j = r.json()
            print(j)

            j = [{"id": i["_id"], "name": i["name"]} for i in j['result']]



            return j

        except Exception as exc:
            raise exc

    def read_document(self,
                      id_document,
                      values=None,
                      timeout=DEFAULT_TIMEOUT
                      ):
        '''
            Metodo para leer un documento
        '''
        try:
            url = self.url + "documents/" + id_document

            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key,
            }

            r = request(method=GET, url=url, timeout=timeout, headers=headers)

            j = r.json()

            res = {}

            if values:
                for i in values:
                    res[i] = j['result'][i] if i in j['result'] else None
            else:
                res = j['result']

            return res

        except Exception as exc:
            raise exc

    def create_company(self,
                       country_code=None,
                       tax_id=None,
                       name=None,
                       timeout=DEFAULT_TIMEOUT):
        '''
            Metodo para crear una empresa
        '''
        try:
            url = self.url + "companies"

            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key,
            }

            data = {
                "countryCode": country_code,
                "taxId": tax_id,
                "name": name
            }

            r = request(method=POST, url=url, headers=headers, data=data, timeout=timeout)

            j = r.json()

            return j

        except Exception as exc:
            raise exc

    def get_companies(self,
                      skip=0,
                      limit=50,
                      timeout=DEFAULT_TIMEOUT
    ):
        '''
            Metodo para obtener empresas
        '''
        try:
            url = self.url + "companies"

            headers = {
                "accept": "application/json",
                "x-api-key": self.api_key,
            }

            payload = {
                "skip": skip,
                "limit": limit
            }

            r = request(method=GET, url=url, timeout=timeout, headers=headers, params=payload)

            j = r.json()['result']

            return j

        except Exception as exc:
            raise exc
