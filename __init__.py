# coding: utf-8
"""
Base para desarrollo de modulos externos.
Para obtener el modulo/Funcion que se esta llamando:
     GetParams("module")

Para obtener las variables enviadas desde formulario/comando Rocketbot:
    var = GetParams(variable)
    Las "variable" se define en forms del archivo package.json

Para modificar la variable de Rocketbot:
    SetVar(Variable_Rocketbot, "dato")

Para obtener una variable de Rocketbot:
    var = GetVar(Variable_Rocketbot)

Para obtener la Opcion seleccionada:
    opcion = GetParams("option")


Para instalar librerias se debe ingresar por terminal a la carpeta "libs"

    pip install <package> -t .

"""
import os
import sys
import traceback


GetParams = GetParams #pylint: disable=undefined-variable,self-assigning-variable
SetVar = SetVar #pylint: disable=undefined-variable,self-assigning-variable
PrintException = PrintException #pylint: disable=undefined-variable,self-assigning-variable


# Add the libs folder to the system path
base_path = tmp_global_obj["basepath"] #pylint: disable=undefined-variable,self-assigning-variable
invofox_directory_path = os.path.join(base_path, "modules", "Invofox")
invofox_libs_path = os.path.join(invofox_directory_path, "libs")

if invofox_libs_path not in sys.path:
    sys.path.append(invofox_libs_path)

from invofoxlib import invofox_auth, DEFAULT_CONNECT_TIMEOUT, DEFAULT_TIMEOUT #pylint: disable=import-error, wrong-import-position, no-name-in-module


global mod_invofox  #pylint: disable=invalid-name,global-at-module-level
global invofox  #pylint: disable=invalid-name,global-at-module-level
SESSION_DEFAULT = "default"
try:
    if not mod_invofox: #pylint: disable=used-before-assignment
        mod_invofox = {SESSION_DEFAULT: {}}
except NameError:
    mod_invofox = {SESSION_DEFAULT: {}}


module = GetParams("module")
session = GetParams("session")

if not session:
    session = SESSION_DEFAULT #pylint: disable=invalid-name


try:
    apikey_session = mod_invofox[session].get("apikey", None)
except KeyError:
    pass

def to_seconds(timeout_value, default):
    timeout = default
    if timeout_value not in (None, ""):
        try:
            timeout = float(timeout_value)
        except ValueError:
            raise Exception("The timeout must be a number in seconds")
        if timeout <= 0:
            raise Exception("The Timeout must be greater than 0")

    return timeout

try:
    if module == "config":
        api = GetParams("api_key")
        result = GetParams("result")
        timeout = GetParams("timeout") or ""

        try:
            timeout = to_seconds(timeout, DEFAULT_CONNECT_TIMEOUT)
            mod_invofox[session] = {
                "apikey": api
            }
            invofox = invofox_auth(mod_invofox[session]["apikey"], timeout)
            SetVar(result, invofox.valid)
            if not invofox.valid:
                raise Exception("Invalid API Key")

        except Exception as e:
            PrintException()
            try:
                res = invofox.valid
            except:
                res = False
            SetVar(result, res)
            raise e

    if module == "upload_documents":
        path_file = GetParams("path_file")
        path_folder = GetParams("path_folder")
        type_document = GetParams("type_document")
        id_company = GetParams("id_company")
        id_load_batch = GetParams("id_load_batch")
        close_batch = GetParams("close_batch")
        additional_data = GetParams("additional_data")
        result = GetParams("result")
        timeout = to_seconds(GetParams("timeout") or "", DEFAULT_TIMEOUT)
        
        
        upload = invofox.upload_documents(
            path_file=path_file,
            path_folder=path_folder,
            type_document=type_document,
            id_company=id_company,
            id_load_batch=id_load_batch,
            close_batch=close_batch,
            additional_data=additional_data,
            timeout=timeout
        )
        SetVar(result, upload)

    if module == "get_documents":
        skip = GetParams("skip")
        limit = GetParams("limit")
        type_document = GetParams("type_document")
        public_state = GetParams("public_state")
        id_company = GetParams("id_company")
        result = GetParams("result")
        timeout = to_seconds(GetParams("timeout") or "", DEFAULT_TIMEOUT)


        documents = invofox.get_documents(
            skip=skip,
            limit=limit,
            type_document=type_document,
            public_state=public_state,
            id_company=id_company,
            timeout=timeout
        )

        SetVar(result, documents)

    if module == "read_document":
        id_document = GetParams("id_document")
        values = GetParams("values")
        result = GetParams("result")
        timeout = to_seconds(GetParams("timeout") or "", DEFAULT_TIMEOUT)

        if values:
            values = values.replace(" ", "").split(",")

        document = invofox.read_document(
            id_document=id_document,
            values=values,
            timeout=timeout
        )

        SetVar(result, document)

    if module == "create_company":
        country_code = GetParams("country_code")
        tax_id = GetParams("tax_id")
        name = GetParams("name")
        result = GetParams("result")
        timeout = to_seconds(GetParams("timeout") or "", DEFAULT_TIMEOUT)

        company = invofox.create_company(
            country_code=country_code,
            tax_id=tax_id,
            name=name,
            timeout=timeout
        )

        SetVar(result, company)

    if module == "get_companies":
        skip = GetParams("skip")
        limit = GetParams("limit")
        result = GetParams("result")
        timeout = to_seconds(GetParams("timeout") or "", DEFAULT_TIMEOUT)

        companies = invofox.get_companies(
            skip=skip,
            limit=limit,
            timeout=timeout
        )

        SetVar(result, companies)

except Exception as e:
    traceback.print_exc()
    PrintException()
    raise e
