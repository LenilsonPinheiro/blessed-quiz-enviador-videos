# 🚀 Guia de Uso do Git - Blessed Quiz Enviador de Vídeos

**Versão:** 1.0  
**Data de Criação:** 2026-02-27

---

## 📋 Índice

1. [Inicialização do Repositório](#inicialização-do-repositório)
2. [Estrutura do Repositório](#estrutura-do-repositório)
3. [Comandos Git Essenciais](#comandos-git-essenciais)
4. [Fluxo de Trabalho](#fluxo-de-trabalho)
5. [Regras de Commit](#regras-de-commit)
6. [Branches](#branches)
7. [Troubleshooting](#troubleshooting)

---

## 🏁 Inicialização do Repositório

### Método Automático (Recomendado)

1. Execute o script `INICIALIZAR_GIT.bat`
2. Siga as instruções na tela
3. Configure o Git (se necessário)
4. Faça o commit inicial

### Método Manual

```bash
# 1. Inicializar repositório
git init

# 2. Adicionar arquivos
git add .

# 3. Fazer commit inicial
git commit -m "Commit inicial: Blessed Quiz Enviador de Videos"

# 4. Adicionar repositório remoto (GitHub/GitLab)
git remote add origin https://github.com/seu-usuario/blessed-quiz-enviador.git

# 5. Fazer push inicial
git push -u origin main
```

---

## 📁 Estrutura do Repositório

```
blessed-quiz-enviador/
├── .git/                          # Repositório Git (gerado automaticamente)
├── .gitignore                     # Arquivos ignorados pelo Git
├── BlessedQuizz_Short_youtube_sender_Choicer_V26.py
├── report_generator.py
├── validate_all_published_videos.py
├── README.md
├── CHANGELOG.md
├── DOCUMENTACAO_IA_COMPLETA.md
├── REGRAS_ATUALIZACAO_OBRIGATORIA.md
├── HISTORICO_EVOLUCAO_DETALHADO.md
├── ENVIADOR DE VIDEOS X/
├── ENVIADOR DE VIDEOS TIKTOK/
├── tests/
├── DEPRECATED/
└── ...
```

---

## 🔧 Comandos Git Essenciais

### Configuração Inicial

```bash
# Configurar nome
git config --global user.name "Seu Nome"

# Configurar email
git config --global user.email "seu.email@exemplo.com"

# Verificar configuração
git config --list
```

### Comandos Básicos

```bash
# Verificar status
git status

# Adicionar arquivos
git add .                    # Todos os arquivos
git add arquivo.py           # Arquivo específico

# Fazer commit
git commit -m "Mensagem descritiva"

# Ver histórico
git log
git log --oneline           # Versão compacta

# Ver diferenças
git diff                    # Mudanças não commitadas
git diff HEAD~1            # Comparar com commit anterior
```

### Trabalhando com Remoto

```bash
# Adicionar repositório remoto
git remote add origin https://github.com/usuario/repositorio.git

# Ver repositórios remotos
git remote -v

# Fazer push
git push origin main

# Fazer pull
git pull origin main

# Clonar repositório
git clone https://github.com/usuario/repositorio.git
```

---

## 🔄 Fluxo de Trabalho

### Fluxo Padrão

```
1. Modificar código
   ↓
2. Verificar mudanças (git status)
   ↓
3. Adicionar arquivos (git add)
   ↓
4. Fazer commit (git commit)
   ↓
5. Fazer push (git push)
```

### Fluxo com Branch

```
1. Criar branch (git checkout -b feature/nova-funcionalidade)
   ↓
2. Modificar código
   ↓
3. Commit (git commit)
   ↓
4. Push branch (git push origin feature/nova-funcionalidade)
   ↓
5. Criar Pull Request (no GitHub/GitLab)
   ↓
6. Merge para main
```

---

## 📝 Regras de Commit

### Formato de Mensagem

```
Tipo: Descrição curta (máximo 50 caracteres)

Descrição detalhada (opcional, máximo 72 caracteres por linha)

- Item 1 de mudanças
- Item 2 de mudanças
- Item 3 de mudanças
```

### Tipos de Commit

- `feat:` Nova funcionalidade
- `fix:` Correção de bug
- `docs:` Mudanças na documentação
- `style:` Formatação, ponto e vírgula, etc (não afeta código)
- `refactor:` Refatoração de código
- `test:` Adição ou correção de testes
- `chore:` Mudanças em build, dependências, etc

### Exemplos

```bash
# Nova funcionalidade
git commit -m "feat: Adicionar opção 7 - Agendamento Triplo Balanceado"

# Correção de bug
git commit -m "fix: Corrigir erro de quota excedida no Report Generator"

# Documentação
git commit -m "docs: Atualizar DOCUMENTACAO_IA_COMPLETA.md com novas funcionalidades"

# Múltiplas mudanças
git commit -m "feat: Adicionar sistema de cache para contagem de vídeos

- Implementar cache de 5 minutos
- Reduzir I/O de disco em 90%
- Acelerar execução em 70%"
```

---

## 🌿 Branches

### Estrutura de Branches

- `main` - Branch principal (produção)
- `develop` - Branch de desenvolvimento
- `feature/*` - Novas funcionalidades
- `fix/*` - Correções de bugs
- `docs/*` - Mudanças na documentação

### Comandos de Branch

```bash
# Criar e mudar para branch
git checkout -b feature/nova-funcionalidade

# Listar branches
git branch

# Mudar de branch
git checkout main

# Deletar branch
git branch -d feature/nova-funcionalidade

# Fazer merge
git checkout main
git merge feature/nova-funcionalidade
```

---

## 🔍 Troubleshooting

### Problemas Comuns

#### 1. Arquivos não estão sendo rastreados

```bash
# Verificar .gitignore
cat .gitignore

# Forçar adição (cuidado!)
git add -f arquivo.py
```

#### 2. Commit errado

```bash
# Desfazer último commit (mantém mudanças)
git reset --soft HEAD~1

# Desfazer último commit (remove mudanças)
git reset --hard HEAD~1
```

#### 3. Conflitos de merge

```bash
# Ver conflitos
git status

# Resolver conflitos manualmente
# Depois:
git add .
git commit -m "Resolve conflitos de merge"
```

#### 4. Push rejeitado

```bash
# Fazer pull primeiro
git pull origin main

# Resolver conflitos
# Depois fazer push novamente
git push origin main
```

---

## 📚 Recursos Adicionais

- [Documentação oficial do Git](https://git-scm.com/doc)
- [GitHub Guides](https://guides.github.com/)
- [GitLab Documentation](https://docs.gitlab.com/)

---

## ✅ Checklist Antes de Push

- [ ] Código testado e funcionando
- [ ] Documentação atualizada
- [ ] CHANGELOG.md atualizado
- [ ] Commit com mensagem descritiva
- [ ] Sem arquivos sensíveis (token.json, etc)
- [ ] .gitignore configurado corretamente

---

**Última Atualização:** 2026-02-27

