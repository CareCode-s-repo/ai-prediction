import os
import json
import logging
from typing import List, Dict
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class InsightsGenerator:
    @staticmethod
    def generate_static(predicted_demand: List[float], predicted_revenue: List[float]) -> Dict[str, str]:
        demand_first_half = sum(predicted_demand[:4]) / 4
        demand_second_half = sum(predicted_demand[4:]) / 4
        demand_trend = "increasing" if demand_second_half > demand_first_half * 1.05 else ("decreasing" if demand_second_half < demand_first_half * 0.95 else "stable")
        
        revenue_first_half = sum(predicted_revenue[:4]) / 4
        revenue_second_half = sum(predicted_revenue[4:]) / 4
        revenue_trend = "increasing" if revenue_second_half > revenue_first_half * 1.05 else ("decreasing" if revenue_second_half < revenue_first_half * 0.95 else "stable")

        if demand_trend == "increasing":
            demand_title = "Puncak Permintaan Hari Raya"
            demand_analysis = "Model forecasting mendeteksi potensi lonjakan permintaan pada minggu-minggu mendatang."
            demand_recommendation = "Disarankan untuk menambah stok persediaan produk guna mengantisipasi lonjakan permintaan konsumen."
        elif demand_trend == "decreasing":
            demand_title = "Penurunan Permintaan Terdeteksi"
            demand_analysis = "Model forecasting mendeteksi tren penurunan permintaan produk untuk beberapa minggu ke depan."
            demand_recommendation = "Disarankan untuk mengurangi jumlah pengadaan stok baru dan fokus pada penjualan sisa stok yang ada."
        else:
            demand_title = "Permintaan Stabil"
            demand_analysis = "Model forecasting menunjukkan bahwa tingkat permintaan produk diperkirakan stabil tanpa fluktuasi besar."
            demand_recommendation = "Pertahankan tingkat persediaan saat ini dan lakukan pemantauan rutin terhadap perputaran stok."

        if revenue_trend == "increasing":
            revenue_title = "Target Keuntungan Terlampaui"
            revenue_analysis = "Pendapatan diproyeksikan mengalami tren kenaikan yang signifikan seiring dengan peningkatan penjualan."
            revenue_recommendation = "Koperasi disarankan untuk memanfaatkan momentum ini dengan memberikan promo menarik atau mengoptimalkan kas untuk modal."
        elif revenue_trend == "decreasing":
            revenue_title = "Penurunan Pendapatan Diantisipasi"
            revenue_analysis = "Proyeksi menunjukkan potensi penurunan pendapatan dalam beberapa minggu ke depan akibat berkurangnya volume penjualan."
            revenue_recommendation = "Koperasi disarankan untuk melakukan efisiensi biaya operasional dan meninjau kembali strategi harga produk."
        else:
            revenue_title = "Pendapatan Stabil"
            revenue_analysis = "Proyeksi menunjukkan tingkat pendapatan cenderung stabil dan konsisten dengan periode sebelumnya."
            revenue_recommendation = "Koperasi disarankan untuk menjaga konsistensi layanan dan memantau arus kas secara berkala."

        return {
            "demand_title": demand_title,
            "demand_analysis": demand_analysis,
            "demand_recommendation": demand_recommendation,
            "revenue_title": revenue_title,
            "revenue_analysis": revenue_analysis,
            "revenue_recommendation": revenue_recommendation
        }

    @staticmethod
    def generate(predicted_demand: List[float], predicted_revenue: List[float]) -> Dict[str, str]:
        api_base = os.getenv("AI_API_BASE", "https://api.iamhc.cn/v1")
        api_key = os.getenv("AI_API_KEY")
        model_name = os.getenv("AI_MODEL", "Qwen3.6-35B-A3B")
        
        if not api_key:
            return InsightsGenerator.generate_static(predicted_demand, predicted_revenue)
        
        try:
            prompt = f"""
            Anda adalah analis bisnis koperasi. Berikan insight/analisis dalam Bahasa Indonesia berdasarkan data proyeksi 8 minggu berikut:
            - Proyeksi Permintaan (Unit per minggu): {predicted_demand}
            - Proyeksi Pendapatan (Rupiah per minggu): {predicted_revenue}
            
            Tugas Anda adalah menghasilkan JSON response yang tepat dengan format berikut:
            {{
                "demand_title": "Judul singkat untuk tren permintaan",
                "demand_analysis": "Analisis detail tentang tren permintaan (1-2 kalimat)",
                "demand_recommendation": "Rekomendasi tindakan taktis stok/operasional (1 kalimat)",
                "revenue_title": "Judul singkat untuk tren pendapatan",
                "revenue_analysis": "Analisis detail proyeksi pendapatan (1-2 kalimat)",
                "revenue_recommendation": "Rekomendasi tindakan taktis pengelolaan uang/arus kas (1 kalimat)"
            }}
            
            Pastikan output Anda HANYA berupa objek JSON valid dan tidak ada teks markdown atau penjelasan tambahan di luar JSON.
            """
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model_name,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.3
            }
            
            with httpx.Client(timeout=30.0) as client:
                response = client.post(f"{api_base}/chat/completions", headers=headers, json=payload)
                if response.status_code != 200:
                    raise Exception(f"API Error (status {response.status_code}): {response.text}")
                
                result_json = response.json()
                content = result_json["choices"][0]["message"]["content"].strip()
                
                # Strip markdown code block formatting if present
                if content.startswith("```"):
                    lines = content.split("\n")
                    if lines[0].startswith("```json") or lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines[-1].startswith("```"):
                        lines = lines[:-1]
                    content = "\n".join(lines).strip()
                
                data = json.loads(content)
                
                required_keys = [
                    "demand_title", "demand_analysis", "demand_recommendation",
                    "revenue_title", "revenue_analysis", "revenue_recommendation"
                ]
                for key in required_keys:
                    if key not in data:
                        raise KeyError(f"Missing key: {key}")
                        
                return data
                
        except Exception as e:
            logger.error(f"Error generating dynamic insights with new API: {str(e)}. Falling back to static insights.")
            return InsightsGenerator.generate_static(predicted_demand, predicted_revenue)
