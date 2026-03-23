// Lidar com Menu e Abas da SPA
document.querySelectorAll('.nav-links li').forEach(item => {
    item.addEventListener('click', (e) => {
        document.querySelectorAll('.nav-links li').forEach(i => i.classList.remove('active'));
        e.target.classList.add('active');
        
        let targetId = e.target.getAttribute('data-target');
        document.querySelectorAll('.page-section').forEach(sec => sec.classList.add('hidden'));
        document.getElementById(targetId).classList.remove('hidden');

        // Carrega as Request Data sempre que uma Aba for selecionada
        loadTransitionalDataForPage(targetId);
    });
});

async function api(url, method = "GET", body = null) {
    let options = { method, headers: { "Content-Type": "application/json" } };
    if (body) options.body = JSON.stringify(body);
    
    let res = await fetch(url, options);
    if (!res.ok) { 
        let err = await res.json(); 
        throw new Error(err.detail || "Ops, ocorreu um erro na requisição do servidor FastAPI!"); 
    }
    return res.json();
}

function loadTransitionalDataForPage(page) {
    if (page === 'clientes') {
        loadClientesTable();
        loadVeiculosDropdown();
    } else if (page === 'estoque') {
        loadPecasTable();
    } else if (page === 'orcamentos') {
        loadOrcamentosView();
    } else if (page === 'dashboard') {
        loadDashboardMatrix();
    }
}

let cachePecasDoBanco = [];

// ================= Clientes e Veículos (POST / GET) ================= //
document.getElementById('form-cliente').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        await api('/api/clientes', 'POST', {
            nome: document.getElementById('cli-nome').value,
            telefone: document.getElementById('cli-tel').value,
            documento: document.getElementById('cli-doc').value
        });
        alert('Cidadão/Cliente registrado com sucesso!');
        e.target.reset();
        loadClientesTable();
        loadVeiculosDropdown(); // Atualiza para eles aparecerem no combo
    } catch(err) { alert(err.message); }
});

document.getElementById('form-veiculo').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        await api('/api/veiculos', 'POST', {
            cliente_id: parseInt(document.getElementById('vei-cliente').value),
            placa: document.getElementById('vei-placa').value,
            modelo: document.getElementById('vei-modelo').value,
            ano: parseInt(document.getElementById('vei-ano').value)
        });
        alert('Placa de Veículo sincronizada com a base do cliente!');
        e.target.reset();
    } catch(err) { alert(err.message); }
});

async function loadClientesTable() {
    let cliObject = await api('/api/clientes');
    let tbody = document.querySelector('#table-clientes tbody');
    tbody.innerHTML = '';
    cliObject.forEach(c => tbody.innerHTML += `<tr><td>${c.nome}</td><td>${c.telefone}</td><td>${c.documento}</td></tr>`);
}

async function loadVeiculosDropdown() {
    let listaClientes = await api('/api/clientes');
    let drop = document.getElementById('vei-cliente');
    drop.innerHTML = '<option value="">(Selecione Associado)</option>';
    listaClientes.forEach(c => drop.innerHTML += `<option value="${c.id}">${c.nome} - (Doc: ${c.documento})</option>`);
}

// ================= Estoque Material da Loja (POST / GET) ================= //
document.getElementById('form-peca').addEventListener('submit', async (e) => {
    e.preventDefault();
    try {
        await api('/api/pecas', 'POST', {
            sku: document.getElementById('pec-sku').value,
            nome: document.getElementById('pec-nome').value,
            qte: parseInt(document.getElementById('pec-qte').value),
            custo: parseFloat(document.getElementById('pec-custo').value),
            venda: parseFloat(document.getElementById('pec-venda').value)
        });
        alert('A API inseriu o catálogo estático interno!');
        e.target.reset();
        loadPecasTable();
    } catch(err) { alert(err.message); }
});

async function loadPecasTable() {
    cachePecasDoBanco = await api('/api/pecas');
    let tbHtml = document.querySelector('#table-pecas tbody');
    tbHtml.innerHTML = '';
    cachePecasDoBanco.forEach(p => tbHtml.innerHTML += `<tr><td><strong style="color:var(--accent-color)">${p.sku}</strong></td><td>${p.nome}</td><td>${p.quantidade_estoque}</td><td>R$ ${p.preco_venda.toFixed(2)}</td></tr>`);
}

// ================= Orçamentos Master ================= //
async function loadOrcamentosView() {
    let veiculosArray = await api('/api/veiculos');
    let slcVec = document.getElementById('orc-veiculo');
    slcVec.innerHTML = '<option value="">[Selecione em que Placa / Veículo é o serviço]</option>';
    veiculosArray.forEach(v => slcVec.innerHTML += `<option value="${v.id}">${v.placa} - Mod: ${v.modelo} (Dono: ${v.cliente})</option>`);
    
    // Preparando o catálogo pra gente injetar combos
    cachePecasDoBanco = await api('/api/pecas');
    document.getElementById('lista-itens').innerHTML = '';
    document.getElementById('orc-success').style.display = 'none';
    document.getElementById('orc-error').style.display = 'none';
    adicionarLinhaCestaComponentes(); // Fornecer 1 caixa pronta
}

document.getElementById('btn-add-item').addEventListener('click', adicionarLinhaCestaComponentes);

function adicionarLinhaCestaComponentes() {
    let frame = document.createElement('div');
    frame.className = 'item-linha';
    
    let boxItens = '<option value="">O que você puxou do estoque?...</option>';
    cachePecasDoBanco.forEach(p => boxItens += `<option value="${p.id}">>> ${p.nome} (Saldos do Server: ${p.quantidade_estoque}) - Unit.: R$ ${p.preco_venda}</option>`);

    frame.innerHTML = `
        <div class="form-group" style="flex:4; margin:0;"><select class="item-sel" required>${boxItens}</select></div>
        <div class="form-group" style="flex:1; margin:0;"><input type="number" class="item-qtd" min="1" value="1" placeholder="Quantidade Aplicada" required></div>
        <button type="button" class="btn-remove-item secondary" onclick="this.parentElement.remove()" style="padding: 0.8rem 1rem;">X</button>
    `;
    document.getElementById('lista-itens').appendChild(frame);
}

document.getElementById('form-orcamento').addEventListener('submit', async (e) => {
    e.preventDefault();
    document.getElementById('orc-success').style.display = 'none';
    
    let errorBox = document.getElementById('orc-error');
    errorBox.style.display = 'none';
    
    let formFramesHTML = document.querySelectorAll('.item-linha');
    let containerRequesters = [];
    
    formFramesHTML.forEach(linhaHTML => {
        let thePecaIDStr = linhaHTML.querySelector('.item-sel').value;
        let volumeStr = linhaHTML.querySelector('.item-qtd').value;
        if(thePecaIDStr) {
            containerRequesters.push({ peca_id: parseInt(thePecaIDStr), quantidade: parseInt(volumeStr) });
        }
    });

    try {
        let resObject = await api('/api/orcamentos', 'POST', {
            veiculo_id: parseInt(document.getElementById('orc-veiculo').value),
            mao_de_obra: parseFloat(document.getElementById('orc-mao-de-obra').value),
            itens: containerRequesters
        });
        
        let painelVitoria = document.getElementById('orc-success');
        painelVitoria.style.display = 'block';
        
        // Atrela o Endpoint do FastAPI que ejeta o PDF dinâmico usando o Jinja2
        document.getElementById('link-download-pdf').href = `/api/orcamentos/${resObject.id}/pdf`;
        
        e.target.reset();
        document.getElementById('lista-itens').innerHTML = ''; // Esvazia o board
        alert(`SUCESSO DO SERVIDOR: O orçamento registrou R$ ${resObject.total.toFixed(2)} e foi feito o abatimento no Banco SQLite para o estoque!`);
        
    } catch(err) {
        errorBox.innerHTML = `<strong>Ação Barrada Pelo Backend! Motivo:</strong> ${err.message}`;
        errorBox.style.display = 'block';
    }
});

async function loadDashboardMatrix() {
    let theHistory = await api('/api/orcamentos');
    let corpoLista = document.querySelector('#table-dashboard-orcamentos tbody');
    corpoLista.innerHTML = '';
    
    // Fazendo um slice para pegar os mais novos, virando e iterando
    theHistory.slice(-10).reverse().forEach(oOrdem => {
        let stringDate = new Date(oOrdem.data).toLocaleString();
        corpoLista.innerHTML += `<tr>
            <td style="font-weight:600; font-size: 0.9em;">#${oOrdem.id} - ${stringDate}</td>
            <td>${oOrdem.veiculo} (${oOrdem.placa})</td>
            <td>R$ ${oOrdem.total.toFixed(2)}</td>
            <td><span style="background: rgba(16, 185, 129, 0.2); color:#10b981; padding: 0.4rem 0.8rem; border-radius: 99px; font-size: 0.8rem; font-weight: 600;">${oOrdem.status}</span></td>
            <td><a href="/api/orcamentos/${oOrdem.id}/pdf" target="_blank" style="color:var(--accent-color); text-decoration:none; font-weight:600;">Abrir Emissão PDF </a></td>
        </tr>`;
    });
}

// Inicia com o Dashboard renderizado
window.onload = () => loadDashboardMatrix();
