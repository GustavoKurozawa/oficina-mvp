import os
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa

class PDFService:
    def __init__(self, template_dir="templates"):
        # Resolve the absolute path of the templates directory relative to the current working directory
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        templates_path = os.path.join(base_dir, template_dir)
        self.env = Environment(loader=FileSystemLoader(templates_path))
    
    def gerar_pdf_orcamento(self, orcamento, veiculo, cliente, itens_com_peca, output_path="orcamento.pdf"):
        template = self.env.get_template('orcamento.html')
        
        # Formatando os dados
        dados = {
            "orcamento": orcamento,
            "veiculo": veiculo,
            "cliente": cliente,
            "itens": itens_com_peca,
            "data_formatada": orcamento.data_criacao.strftime("%d/%m/%Y %H:%M")
        }
        
        html_out = template.render(dados)
        
        # xhtml2pdf para transformar o HTML renderizado em PDF
        with open(output_path, "w+b") as result_file:
            pisa_status = pisa.CreatePDF(html_out, dest=result_file)
            
        if pisa_status.err:
            raise Exception("Erro ao gerar PDF com xhtml2pdf")
            
        return output_path
