using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using pyrhonApi.Models;
using Python.Runtime;
using System.Text.Json;

namespace pyrhonApi.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    public class PythonController : ControllerBase
    {
        public void Initialize()
        {
            PythonEngine.Initialize();
            PythonEngine.BeginAllowThreads();

        }
        [HttpGet("token")]
        public async Task<OrgTokenSalesforce> GetTokenOrgDamasco()
        {
            OrgTokenSalesforce orgTokenSalesforce = new OrgTokenSalesforce();

            //cambiar por el del servidor
            //Runtime.PythonDLL = @"C:\Users\david\AppData\Local\Programs\Python\Python312\python312.dll";
            if (!PythonEngine.IsInitialized)
            {
                Initialize();
            }

            try
            {
                if (orgTokenSalesforce.access_token == null)
                {

                    using (Py.GIL())
                    {

                        dynamic sys = Py.Import("sys");
                        // Get the directory where your C# application is running (the service executable)
                        string serviceDir = AppDomain.CurrentDomain.BaseDirectory;
                        sys.path.append(serviceDir);
                        var pythonScript = Py.Import("getacctok");
                        var result = pythonScript.InvokeMethod("getToken");
                        var res = result.ToString();
                        orgTokenSalesforce = JsonSerializer.Deserialize<OrgTokenSalesforce>(res);

                        //  Console.WriteLine(orgTokenSalesforce.access_token);


                        //PythonEngine.Shutdown();
                    }

                }
                else
                {
                    Console.WriteLine("sigue");
                }
            }
            catch (Exception ex)
            {
                // _logger.LogInformation(ex.Message);
                Console.WriteLine(ex.Message);
            }


            return orgTokenSalesforce;
        }
    }
}
