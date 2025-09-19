if (!window.socketIO) {
    window.socketIO = io();
}
const socketIO = window.socketIO;

socketIO.on('nova_chamada', function(data) {
    window.ramalBanco = data.ramal;
    window.idBanco = data.id;
    console.log('Ramal recebido do banco:', window.ramalBanco, 'ID:', window.idBanco);

    fetch('/chamadas_tbody')
        .then(res => res.text())
        .then(html => {
            document.querySelector('.lista-container tbody').innerHTML = html;
            aplicarListenersTelefone();
            if (window.bindTelefoneLinha) window.bindTelefoneLinha();
        });
});

// ===================== CAMPOS FORA DO MODAL =====================
function preencherCamposForaModal(loja, pos, operador, row, id) {
    document.getElementById('input-loja').value = loja !== '-' ? loja : '';
    document.getElementById('input-pos').value = pos !== '-' ? pos : '';
    document.getElementById('input-operador').value = operador !== '-' ? operador : '';
    window.linhaSelecionada = row;
    window.linhaId = id;

    document.querySelectorAll('.lista-container tbody tr').forEach(tr => tr.classList.remove('linha-selecionada'));
    row.classList.add('linha-selecionada');

    if (loja !== '-' && pos !== '-') {
        fetch('/get_camera_url', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ cod_loja: loja, cod_pos: pos })
        })
        .then(res => res.json())
        .then(data => {
            document.querySelector('.caixa img').src = data.success
                ? '/video_feed?rtsp_url=' + encodeURIComponent(data.rtsp_url)
                : '';
            if (!data.success) alert('Câmera não encontrada!');
        });
    }
}

// ===================== CAMPOS DO MODAL =====================
function preencherCamposModal(loja, pos, operador, row, id) {
    document.getElementById('input-loja-modal').value = loja !== '-' ? loja : '';
    document.getElementById('input-pos-modal').value = pos !== '-' ? pos : '';
    document.getElementById('input-operador-modal').value = operador !== '-' ? operador : '';
    window.linhaSelecionada = row;
    window.codigoSelecionado = id;

    document.querySelectorAll('.lista-container tbody tr').forEach(tr => tr.classList.remove('linha-selecionada'));
    row.classList.add('linha-selecionada');
}

// ===================== ACESSO REMOTO =====================
function abrirAcessoRemotoNoIframe(codigo, token) {
    const container = document.getElementById('iframe-container');
    container.style.display = 'flex';
    container.innerHTML = '';

    const iframe = document.createElement('iframe');
    iframe.name = 'acessoRemotoIframe';
    iframe.style.width = '100%';
    iframe.style.height = '100%';
    iframe.style.border = 'none';
    container.appendChild(iframe);

    const form = document.createElement('form');
    form.method = 'POST';
    form.action = 'http://node0107.mr-grupo.com:8000/acessar_externo';
    form.target = 'acessoRemotoIframe';
    form.style.display = 'none';

    const codeInput = document.createElement('input');
    codeInput.name = 'code';
    codeInput.value = codigo;
    form.appendChild(codeInput);

    const tokenInput = document.createElement('input');
    tokenInput.name = 'token';
    tokenInput.value = token;
    form.appendChild(tokenInput);

    document.body.appendChild(form);
    form.submit();
    setTimeout(() => document.body.removeChild(form), 1000);
}

// ===================== MODAL DE ATENDIMENTO =====================
function abrirModalAtendimento(cameraUrl, id) {
    console.log('Abrindo modal com cameraUrl:', cameraUrl);
    document.getElementById('modal-atendimento').style.display = 'flex';
    setTimeout(() => {
        document.getElementById('modal-camera-img').src = cameraUrl || '';
    }, 500); // 100ms de delay
    const codigo = id || window.codigoSelecionado || "808-861-224-890";
    const token = "tobey_maguire_agora_quer_ser_o_benson@102938Tr@ns1721";
    abrirAcessoRemotoNoIframe(codigo, token);
    document.body.style.overflowY = 'hidden';
}
window.abrirModalAtendimento = abrirModalAtendimento; // Torna global

// ===================== BOTÃO SALVAR MODAL =====================
document.addEventListener('DOMContentLoaded', function () {
    const btnSalvar = document.getElementById('btn-salvar-modal');

    if (btnSalvar) {
        btnSalvar.addEventListener('click', function () {
            let cod_loja = document.getElementById('input-loja-modal').value;
            let cod_pos = document.getElementById('input-pos-modal').value;
            let nome_operador = document.getElementById('input-operador-modal').value;
            let operacao = document.getElementById('input-operacao-modal').value;
            let descricao = document.getElementById('descricao-modal').value;
            let id = window.codigoSelecionado;

            fetch('/atualizar_status', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    id,
                    cod_loja,
                    cod_pos,
                    nome_operador,
                    operacao,
                    descricao,
                    status: 2
                })
            })
                .then(res => res.json())
                .then(data => {
                    if (data.success) {
                        if (window.linhaSelecionada) {
                            window.linhaSelecionada.style.backgroundColor = '#4caf50';
                            setTimeout(() => window.linhaSelecionada.remove(), 800);
                        }

                        ['input-loja-modal', 'input-pos-modal', 'input-operador-modal', 'input-operacao-modal', 'descricao-modal']
                            .forEach(id => document.getElementById(id).value = '');

                        fecharModalAtendimento();
                    } else {
                        alert('Erro ao salvar: ' + (data.error || ''));
                    }
                });
        });
    }
});


// ===================== BOTÕES TELEFONE =====================
function aplicarListenersTelefone() {
    document.querySelectorAll('.telefone-botao-linha').forEach(function(btn) {
        btn.onclick = function(e) {
            e.stopPropagation();
            const row = this.closest('tr');
            animarLinhaSelecionada(row); // Chama animação
            console.log('Botão telefone clicado:', row);

            const id = this.getAttribute('data-id');
            const cod_loja = this.getAttribute('data-cod-loja');
            const cod_pos = this.getAttribute('data-cod-pos');
            const nome_operador = row.children[3].textContent;

            document.querySelectorAll('.lista-container tbody tr').forEach(tr => tr.classList.remove('linha-selecionada'));
            row.classList.add('linha-selecionada');

            preencherCamposModal(cod_loja, cod_pos, nome_operador, row, id);

            fetch('/atualizar_status', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ id: id, status: 1 })
            })
            .then(() => {
                fetch('/get_camera_url', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ cod_loja, cod_pos })
                })
                .then(res => res.json())
                .then(data => {
                    let cameraUrl = data.success
                        ? '/video_feed?rtsp_url=' + encodeURIComponent(data.rtsp_url)
                        : '';
                    console.log('URL da câmera para o modal:', cameraUrl, data.rtsp_url);
                    abrirModalAtendimento(cameraUrl, id);
                });
            });
        };
    });
}

// ===================== FECHAR MODAL ATENDIMENTO =====================
function fecharModalAtendimento() {
    document.getElementById('modal-atendimento').style.display = 'none';
    document.body.style.overflowY = 'auto';
}
window.fecharModalAtendimento = fecharModalAtendimento; // Torna global



