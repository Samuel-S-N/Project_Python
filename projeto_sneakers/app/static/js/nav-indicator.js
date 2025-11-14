document.addEventListener('DOMContentLoaded', function() {
    const navMenu = document.querySelector('.nav-menu');
    const navIndicator = document.querySelector('.nav-indicator');
    const navLinks = document.querySelectorAll('.nav-link[data-page]');
    const body = document.body;
    
    // Verifica se está em uma página de autenticação
    const isAuthPage = body.classList.contains('auth-page');
    
    if (!navMenu || !navIndicator || navLinks.length === 0) {
        return;
    }
    
    // Se estiver em página de autenticação, esconde o indicador e retorna
    if (isAuthPage) {
        navIndicator.style.display = 'none';
        return;
    }

    // Função para atualizar a posição do indicador
    function updateIndicator(activeLink) {
        if (!activeLink || activeLink.classList.contains('logout-link') || activeLink.classList.contains('btn-primary')) {
            navIndicator.style.opacity = '0';
            navIndicator.style.width = '0';
            return;
        }

        // Usa getBoundingClientRect para calcular posições precisas
        const navMenuRect = navMenu.getBoundingClientRect();
        const linkRect = activeLink.getBoundingClientRect();
        
        // Calcula a posição relativa ao menu
        const left = linkRect.left - navMenuRect.left;
        const width = linkRect.width;
        
        // Verifica se as dimensões são válidas
        if (width > 0 && left >= 0) {
            // Atualiza a posição e largura do indicador
            navIndicator.style.transform = `translateX(${left}px)`;
            navIndicator.style.width = `${width}px`;
            navIndicator.style.opacity = '1';
        } else {
            // Se as dimensões não são válidas, esconde o indicador
            navIndicator.style.opacity = '0';
            navIndicator.style.width = '0';
        }
    }

    // Função para encontrar o link ativo baseado na URL
    function findActiveLink() {
        const currentPath = window.location.pathname;
        
        // Remove a barra inicial e pega o primeiro segmento
        const pathSegments = currentPath.split('/').filter(segment => segment);
        let currentPage = pathSegments[0];
        
        // Se não há segmentos, estamos na página inicial (catálogo)
        if (!currentPage || currentPage === '') {
            currentPage = 'catalogo';
        }
        
        // Mapeia as rotas para os data-page
        const routeMap = {
            '': 'catalogo',
            'catalogo': 'catalogo',
            'favorites': 'favoritos',
            'favoritos': 'favoritos',
            'login': 'login',
            'register': 'register'
        };
        
        const pageKey = routeMap[currentPage] || 'catalogo';
        
        // Procura o link correspondente
        let activeLink = null;
        navLinks.forEach(link => {
            link.classList.remove('active');
            if (link.getAttribute('data-page') === pageKey) {
                activeLink = link;
                link.classList.add('active');
            }
        });
        
        return activeLink;
    }

    // Função para inicializar o indicador
    function initIndicator() {
        const activeLink = findActiveLink();
        if (activeLink && !activeLink.classList.contains('logout-link') && !activeLink.classList.contains('btn-primary')) {
            // Usa requestAnimationFrame para garantir que o layout está renderizado
            requestAnimationFrame(() => {
                updateIndicator(activeLink);
            });
        } else if (activeLink) {
            // Se é um link especial (logout ou btn-primary), esconde o indicador
            navIndicator.style.opacity = '0';
            navIndicator.style.width = '0';
        }
    }

    // Inicializa o indicador após o DOM estar pronto
    initIndicator();

    // Também inicializa após um delay para garantir que as fontes estão carregadas
    setTimeout(() => {
        initIndicator();
    }, 150);

    // Atualiza após o carregamento completo da página
    window.addEventListener('load', function() {
        setTimeout(() => {
            initIndicator();
        }, 100);
    });

    // Atualiza o indicador quando um link é clicado
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            // Remove a classe active de todos os links
            navLinks.forEach(l => l.classList.remove('active'));
            
            // Adiciona a classe active ao link clicado
            this.classList.add('active');
            
            // Atualiza o indicador imediatamente
            updateIndicator(this);
        });
    });

    // Atualiza o indicador quando a janela é redimensionada
    let resizeTimeout;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimeout);
        resizeTimeout = setTimeout(() => {
            const activeLink = document.querySelector('.nav-link.active[data-page]');
            if (activeLink) {
                updateIndicator(activeLink);
            }
        }, 250);
    });
});
