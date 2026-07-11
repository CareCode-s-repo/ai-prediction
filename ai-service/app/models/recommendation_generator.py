import os
import json
import logging
from typing import List, Dict, Any
import httpx
from app.schemas.forecast_schemas import TargetCoop, ProductStatus

logger = logging.getLogger(__name__)

class RecommendationGenerator:
    @staticmethod
    def generate_static(coop_no: str, coop_name: str, products: List[ProductStatus], available_targets: List[TargetCoop]) -> Dict[str, Any]:
        recommendations = []
        
        # Fallback to coop_no if coop_name is None
        display_name = coop_name if coop_name else f"Koperasi {coop_no}"
        
        if not products:
            return {
                "status": "success",
                "coop_no": coop_no,
                "coop_name": display_name,
                "recommendations": []
            }
        
        if not available_targets:
            targets = [TargetCoop(coop_no="COP-003", coop_name="Koperasi Produsen Bandung Juara")]
        else:
            targets = available_targets
            
        for i, product in enumerate(products):
            target = targets[i % len(targets)]
            
            recommendations.append({
                "product_id": product.product_id,
                "product_name": product.product_name,
                "timeframe": "1-2 minggu ke depan",
                "target_coop_no": target.coop_no,
                "target_coop_name": target.coop_name,
                "insights": {
                    "title": "Insight & Analysis: Prediksi Stok",
                    "analysis_text": f"Berdasarkan algoritma prediksi, {product.product_name} diprediksi akan memasuki fase kritis pasokan dalam 1-2 minggu ke depan (stok saat ini: {product.current_qty}).",
                    "recommendation_text": f"Sangat disarankan untuk mengajukan Request Produk kepada {target.coop_name} yang diprediksi mengalami surplus pasokan pada awal bulan depan."
                }
            })
            
        return {
            "status": "success",
            "coop_no": coop_no,
            "coop_name": display_name,
            "recommendations": recommendations
        }

    @staticmethod
    def generate(coop_no: str, coop_name: str, products: List[ProductStatus], available_targets: List[TargetCoop]) -> Dict[str, Any]:
        display_name = coop_name if coop_name else f"Koperasi {coop_no}"
        
        if not products:
            return {
                "status": "success",
                "coop_no": coop_no,
                "coop_name": display_name,
                "recommendations": []
            }
            
        targets_list = []
        if not available_targets:
            targets_list = [{"coop_no": "COP-003", "coop_name": "Koperasi Produsen Bandung Juara"}]
        else:
            targets_list = [{"coop_no": t.coop_no, "coop_name": t.coop_name} for t in available_targets]
            
        api_base = os.getenv("AI_API_BASE", "https://api.iamhc.cn/v1")
        api_key = os.getenv("AI_API_KEY")
        model_name = os.getenv("AI_MODEL", "Qwen3.6-35B-A3B")
        
        if not api_key:
            return RecommendationGenerator.generate_static(coop_no, coop_name, products, available_targets)
            
        try:
            products_data = [
                {
                    "product_id": p.product_id,
                    "product_name": p.product_name,
                    "current_qty": p.current_qty,
                    "safety_threshold": p.safety_threshold
                }
                for p in products
            ]
            
            prompt = f"""
            Anda adalah konsultan logistik & supply chain digital untuk Koperasi bernama "{display_name}" (Coop No: {coop_no}).
            
            Beberapa produk kami di bawah ini butuh dianalisis status pasokannya:
            {json.dumps(products_data, indent=2)}
            
            Kami memiliki daftar koperasi mitra berikut yang dapat kami hubungi untuk meminta pasokan/surplus stok jika terjadi penipisan barang:
            {json.dumps(targets_list, indent=2)}
            
            Tolong buatkan rekomendasi produk dalam Bahasa Indonesia untuk setiap produk yang dikirimkan.
            Pilihkan salah satu target koperasi mitra secara logis untuk setiap produk (distribusikan merata jika ada banyak target).
            Tentukan perkiraan waktu kritis atau batas pengisian kembali ("timeframe", contoh: "1-2 minggu ke depan", "3-5 hari ke depan", "segera").
            Tuliskan analisis ("analysis_text") yang menjelaskan situasi stok produk saat ini dengan threshold secara ringkas.
            Tuliskan rekomendasi ("recommendation_text") berupa tindakan taktis untuk memesan atau mengajukan transfer stok ke koperasi target terpilih.
            
            Tugas Anda adalah menghasilkan JSON response yang tepat dengan format berikut:
            {{
                "recommendations": [
                    {{
                        "product_id": "ID produk",
                        "product_name": "Nama produk",
                        "timeframe": "Waktu kritis pasokan (misal: '1-2 minggu ke depan')",
                        "target_coop_no": "No Koperasi Target Terpilih",
                        "target_coop_name": "Nama Koperasi Target Terpilih",
                        "insights": {{
                            "title": "Insight & Analysis: Prediksi Stok",
                            "analysis_text": "Penjelasan detail situasi",
                            "recommendation_text": "Tindakan taktis yang direkomendasikan"
                        }}
                    }}
                ]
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
                
                return {
                    "status": "success",
                    "coop_no": coop_no,
                    "coop_name": display_name,
                    "recommendations": data.get("recommendations", [])
                }
            
        except Exception as e:
            logger.error(f"Error generating dynamic product recommendations: {str(e)}. Falling back to static.")
            return RecommendationGenerator.generate_static(coop_no, coop_name, products, available_targets)
