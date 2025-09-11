import asyncio
import os
from playwright.async_api import async_playwright

# Datos de login
URL_LOGIN = "https://micuenta.somoselagua.com.ar/login"
EMAIL = "silicatosarg@yahoo.com.ar"
PASSWORD = "2024972"

# Carpeta de descargas
CARPETA_DESCARGAS = r"D:\Sil\Automatizaciones\Facturas de servicios\JUMILIANO\facturas"

async def main():
    os.makedirs(CARPETA_DESCARGAS, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(accept_downloads=True)
        page = await context.new_page()

        # 1. Login
        await page.goto(URL_LOGIN)
        await page.wait_for_selector("#email")
        await page.fill("#email", EMAIL)
        await page.fill("#password", PASSWORD)
        await page.click("button[type='submit']")

        # 2. Ir a historial de facturas
        await page.wait_for_selector("a[href='/dashboard/historial']", timeout=60000)
        await page.click("a[href='/dashboard/historial']")

        # 3. Esperar la tabla de documentos
        await page.wait_for_selector("table", timeout=60000)

        # 4. Buscar filas con botones de descarga
        todas_filas = await page.query_selector_all("table tbody tr")
        filas_con_pdf = []

        for fila in todas_filas:
            boton_descarga = await fila.query_selector("button.flex")
            if boton_descarga:
                numero_factura = await fila.eval_on_selector("td:nth-child(1)", "el => el.innerText.trim()")
                # Solo facturas que empiezan con "A"
                if numero_factura.startswith("A"):
                    filas_con_pdf.append((fila, numero_factura, boton_descarga))

        print(f"Se encontraron {len(filas_con_pdf)} facturas que empiezan con A.")

        # Tomar las primeras 4 (más nuevas, porque ya están de arriba hacia abajo)
        ultimas_4 = filas_con_pdf[:4]

        for fila, numero_factura, boton_descarga in ultimas_4:
            nombre_archivo = f"JUMILIANO_{numero_factura}.pdf"
            ruta_archivo = os.path.join(CARPETA_DESCARGAS, nombre_archivo)

            # Saltar si ya está descargada
            if os.path.exists(ruta_archivo):
                print(f"Factura {numero_factura} ya descargada. Saltando...")
                continue

            # Descargar PDF
            print(f"Descargando factura {numero_factura}...")
            async with page.expect_download() as download_info:
                await boton_descarga.click()
            download = await download_info.value
            await download.save_as(ruta_archivo)
            print(f"Descargada: {nombre_archivo}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
