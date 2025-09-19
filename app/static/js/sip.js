const sipSocket = new JsSIP.WebSocketInterface('ws://192.168.99.99:8088/ws');
const configuration = {
  sockets: [sipSocket],
  uri: 'sip:901@192.168.99.99:5060',
  password: '1234'
};

const ua = new JsSIP.UA(configuration);
ua.start();

let currentSession = null;

// Receber chamada
ua.on('newRTCSession', function(e) {
  const session = e.session;
  if (session.direction === 'incoming') {
    window.currentSession = session;

    // Extraia o ramal do SIP INVITE
    let ramal = null;

    // Tente extrair do remote_identity.uri (mais confiável no JsSIP)
    if (session.remote_identity && session.remote_identity.uri) {
      const uriStr = typeof session.remote_identity.uri === 'string'
        ? session.remote_identity.uri
        : session.remote_identity.uri.toString();
      const match = uriStr.match(/^sip:(\d+)@/);
      if (match) ramal = match[1];
    }

    // Se não encontrar, tente pelo request.from.uri (fallback)
    if (!ramal && session.request && session.request.from && session.request.from.uri) {
      const uriStr = typeof session.request.from.uri === 'string'
        ? session.request.from.uri
        : session.request.from.uri.toString();
      const match = uriStr.match(/^sip:(\d+)@/);
      if (match) ramal = match[1];
    }

    if (window.currentSession) {
      window.currentSession.ramal = ramal;
      // Associe idBanco se já estiver disponível
      if (window.idBanco && window.ramalBanco === ramal) {
        window.currentSession.idBanco = window.idBanco;
        console.log('Associado idBanco à sessão SIP:', window.idBanco);
      }
    }

    console.log('Ramal SIP recebido:', ramal);


    // Aguarde o peerconnection estar pronto
    session.on('peerconnection', function(data) {
      if (data.peerconnection) {
        data.peerconnection.addEventListener('track', function(event) {
          const audio = document.getElementById('audio-chamada');
          if (audio) {
            audio.srcObject = event.streams[0];
            audio.play();
          }
        });
      }
    });

    session.on('progress', function(e) {
      if (e.originator === 'remote' && e.response && e.response.status_code === 180) {
        // Está tocando (ringing)
        // Aqui você pode habilitar o botão se quiser
      }
    });
  }
});

// Atender chamada ao clicar em qualquer botão .telefone-botao-linha
function bindTelefoneLinha() {
  document.querySelectorAll('.telefone-botao-linha').forEach(btn => {
    btn.disabled = !window.currentSession; // Só habilita se houver sessão SIP

    btn.onclick = function(e) {
      e.stopPropagation();

      const ramalBtn = btn.getAttribute('data-ramal');
      const idBtn = btn.getAttribute('data-id');

      console.log('Clique no botão:', { dataRamal: ramalBtn, dataId: idBtn });
      console.log('currentSession:', window.currentSession);

      if (
        window.currentSession &&
        window.currentSession.ramal === ramalBtn
      ) {
        // Se idBanco não estiver setado, associe agora
        if (!window.currentSession.idBanco && window.idBanco && window.ramalBanco === ramalBtn) {
          window.currentSession.idBanco = window.idBanco;
          console.log('Forçando associação idBanco no clique:', window.idBanco);
        }

        console.log('Atendendo chamada SIP para ramal', ramalBtn, 'id', idBtn);

        window.currentSession.answer({ mediaConstraints: { audio: true, video: false } });

        const cod_loja = btn.getAttribute('data-cod-loja');
        const cod_pos = btn.getAttribute('data-cod-pos');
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
          abrirModalAtendimento(cameraUrl, idBtn);

          // Acesso remoto: use o idBtn como código, ou ajuste conforme seu fluxo
          const codigo = "808-861-224-890";
          const token = "tobey_maguire_agora_quer_ser_o_benson@102938Tr@ns1721";
          if (window.abrirAcessoRemotoNoIframe) {
            window.abrirAcessoRemotoNoIframe(codigo, token);
          }
        });

        document.querySelectorAll('.telefone-botao-linha').forEach(b => b.disabled = true);
      } else {
        console.error('Nenhuma chamada SIP pendente para ramal', ramalBtn, 'id', idBtn);
      }
    };
  });
}
window.bindTelefoneLinha = bindTelefoneLinha;

// Exemplo de chamada da função após montar a tabela
function atualizarListaChamadas() {
    console.log("Chamadas: iniciando fetch...");
    fetch('/get_chamadas')
        .then(response => response.json())
        .then((data) => {
            console.log("Chamadas recebidas:", data);
            if (data.success && Array.isArray(data.chamadas)) {
                const tbody = document.querySelector('.lista-container tbody');
                if (!tbody) {
                  console.error('tbody .lista-container não encontrado!');
                  return;
                }
                tbody.innerHTML = '';
                data.chamadas.forEach(row => {
                    const tr = document.createElement('tr');
                    tr.setAttribute('data-id', row.id);
                    tr.style.cursor = 'pointer';
                    tr.className = row.status == 1 ? 'chamada-atendida' : '';
                    tr.innerHTML = `
    <td>${row.id}</td>
    <td>${row.cod_loja || '-'}</td>
    <td>${row.cod_pos || '-'}</td>
    <td>${row.nome_operador || '-'}</td>
    <td>${row.data_hora || '-'}</td>
    <td>
        <button class="telefone-botao-linha"
            data-id="${row.id}"
            data-cod-loja="${row.cod_loja}"
            data-cod-pos="${row.cod_pos}"
            data-ramal="${row.ramal || ''}"
            style="background:transparent;border:none;cursor:pointer;padding:0;">
            <img src="/static/img/telephone.jpg" alt="Telefone" style="width:15px;height:13px;">
        </button>
    </td>
`;
                    tr.classList.add('tr-fadein');
                    setTimeout(() => tr.classList.remove('tr-fadein'), 1000);

                    tbody.appendChild(tr);
                });
                bindTelefoneLinha(); // <-- Isso é essencial!
            }
        })
        .catch(error => {
            console.error('Erro ao atualizar chamadas:', error);
        });
}

// Chame ao carregar a página
window.onload = function() {
    atualizarListaChamadas();
};

function abrirModalAtendimento(cameraUrl, id) {
    document.getElementById('modal-atendimento').style.display = 'flex';
    document.getElementById('modal-camera-img').src = cameraUrl || '';
    // ...restante do código...
}

socketIO.on('nova_chamada', function(data) {
    window.ramalBanco = data.ramal;
    window.idBanco = data.id;
    console.log('Ramal recebido do banco:', window.ramalBanco, 'ID:', window.idBanco);

    // Associe o idBanco à sessão SIP se o ramal bater
    if (window.currentSession && window.currentSession.ramal === data.ramal) {
        window.currentSession.idBanco = data.id;
        console.log('Associado idBanco à sessão SIP (via websocket):', data.id);
    }

    // Atualize a tabela normalmente
    fetch('/chamadas_tbody')
        .then(res => res.text())
        .then(html => {
            document.querySelector('.lista-container tbody').innerHTML = html;
            if (window.bindTelefoneLinha) window.bindTelefoneLinha();
        });
});

console.log('currentSession:', window.currentSession);
console.log('currentSession.ramal:', window.currentSession && window.currentSession.ramal);
console.log('currentSession.idBanco:', window.currentSession && window.currentSession.idBanco);

