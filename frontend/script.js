// ==================== API Configuration ====================
const API_BASE = '/api';

// ==================== Utility Functions ====================

function showStatus(message, type = 'info', elementId = 'analysisStatus') {
    const statusEl = document.getElementById(elementId);
    if (!statusEl) return;
    
    let bgColor = 'bg-blue-50 text-blue-700 border-blue-200';
    if (type === 'success') bgColor = 'bg-green-50 text-green-700 border-green-200';
    if (type === 'error') bgColor = 'bg-red-50 text-red-700 border-red-200';
    if (type === 'loading') bgColor = 'bg-amber-50 text-amber-700 border-amber-200';

    statusEl.innerHTML = `<div class="p-5 rounded-2xl border ${bgColor} text-sm font-bold animate-pulse shadow-sm text-center">${message}</div>`;

    if (type !== 'loading') {
        setTimeout(() => {
            statusEl.innerHTML = '';
        }, 5000);
    }
}

function getScoreColorClass(score) {
    if (score >= 90) return 'bg-green-100 text-green-800 border-green-200';
    if (score >= 70) return 'bg-blue-100 text-blue-800 border-blue-200';
    return 'bg-amber-100 text-amber-800 border-amber-200';
}

function parseJsonArray(value) {
    if (Array.isArray(value)) return value;
    if (!value) return [];
    if (typeof value === 'string') {
        try {
            const parsed = JSON.parse(value);
            return Array.isArray(parsed) ? parsed : [];
        } catch (e) {
            return value.split(',').map(s => s.trim()).filter(s => s);
        }
    }
    return [];
}

async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method,
            headers: { 'Content-Type': 'application/json' }
        };
        if (data) options.body = JSON.stringify(data);
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || `Error ${response.status}`);
        return result;
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// ==================== Tab Navigation ====================

document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        const tabName = e.target.getAttribute('data-tab');
        
        document.querySelectorAll('.tab-btn').forEach(b => {
            b.classList.remove('active', 'border-blue-600', 'text-blue-600');
            b.classList.add('border-transparent', 'text-slate-400');
        });
        
        e.target.classList.remove('border-transparent', 'text-slate-400');
        e.target.classList.add('active', 'border-blue-600', 'text-blue-600');
        
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        document.getElementById(tabName).classList.add('active');

        if (tabName === 'upload') loadCandidates();
        else if (tabName === 'matches' || tabName === 'analyze') loadCandidatesForSelects();
        else if (tabName === 'results') loadResults();
    });
});

// ==================== File Upload ====================

const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileList = document.getElementById('fileList');

if (uploadArea) {
    uploadArea.onclick = () => fileInput.click();
    uploadArea.ondragover = (e) => { e.preventDefault(); uploadArea.classList.add('bg-slate-50', 'border-blue-400'); };
    uploadArea.ondragleave = () => uploadArea.classList.remove('bg-slate-50', 'border-blue-400');
    uploadArea.ondrop = (e) => {
        e.preventDefault();
        uploadArea.classList.remove('bg-slate-50', 'border-blue-400');
        handleFiles(e.dataTransfer.files);
    };
}

if (fileInput) fileInput.onchange = (e) => handleFiles(e.target.files);

async function handleFiles(files) {
    if (files.length === 0) return;
    fileList.innerHTML = '';
    const formData = new FormData();
    for (let file of files) {
        formData.append('files', file);
        const item = document.createElement('div');
        item.className = 'flex items-center justify-between p-4 bg-slate-50 rounded-2xl border border-slate-200 text-sm animate-entry';
        item.innerHTML = `<span class="font-bold text-slate-700">${file.name}</span><span class="text-blue-600 animate-pulse font-black uppercase tracking-widest text-[10px]">Processing AI...</span>`;
        fileList.appendChild(item);
    }

    try {
        const response = await fetch(`${API_BASE}/upload`, { method: 'POST', body: formData });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Upload failed');
        
        fileList.innerHTML = '';
        result.results.forEach(res => {
            const item = document.createElement('div');
            item.className = 'flex items-center justify-between p-4 bg-green-50 rounded-2xl border border-green-200 text-sm animate-entry';
            item.innerHTML = `<span class="font-bold text-green-800">${res.candidate.name}</span><span class="text-green-600 font-black uppercase tracking-widest text-[10px]">✓ Done</span>`;
            fileList.appendChild(item);
        });
        showStatus(`${result.count} resumes analyzed!`, 'success', 'analysisStatus');
        loadCandidates();
    } catch (error) {
        fileList.innerHTML = `<div class="p-4 bg-red-50 text-red-700 rounded-2xl border border-red-200 text-sm font-bold">Error: ${error.message}</div>`;
    }
    fileInput.value = '';
}

// ==================== Candidate Management ====================

async function loadCandidates() {
    try {
        const result = await apiCall('/upload');
        const list = document.getElementById('candidatesList');
        const countEl = document.getElementById('candidateCount');
        
        if (countEl) countEl.textContent = `${result.candidates.length} PROFILES`;

        if (!result.candidates || result.candidates.length === 0) {
            list.innerHTML = '<p class="text-slate-300 text-xs font-black uppercase tracking-[0.3em] col-span-full text-center py-32 italic">No candidates found</p>';
            return;
        }
        list.innerHTML = '';
        result.candidates.forEach((c, index) => {
            const roles = parseJsonArray(c.preferred_roles).slice(0, 2).join(', ');
            const card = document.createElement('div');
            card.className = 'bg-white rounded-[2.5rem] border border-slate-200 p-8 hover:border-blue-400 hover:shadow-2xl hover:shadow-slate-200/50 transition-all group animate-entry';
            card.style.animationDelay = `${index * 0.08}s`;
            card.innerHTML = `
                <div class="mb-6">
                    <h3 class="text-lg font-black text-slate-900 group-hover:text-blue-600 transition-colors uppercase tracking-tight">${c.name}</h3>
                </div>
                <div class="space-y-4 text-sm text-slate-600 mb-8 text-left">
                    <div class="flex items-center gap-4">
                        <div class="w-10 h-10 rounded-2xl bg-slate-100 flex items-center justify-center text-lg shadow-inner">📊</div>
                        <div>
                            <p class="text-[10px] font-black text-slate-400 uppercase tracking-widest leading-none mb-1">Experience</p>
                            <p class="font-bold text-slate-800">${c.experience_years} years</p>
                        </div>
                    </div>
                    <div class="flex items-start gap-4">
                        <div class="w-10 h-10 rounded-2xl bg-slate-100 flex items-center justify-center text-lg shadow-inner">🎯</div>
                        <div class="flex-1">
                            <p class="text-[10px] font-black text-slate-400 uppercase tracking-widest leading-none mb-1">Target Roles</p>
                            <p class="font-bold text-slate-800 leading-tight">${roles || 'Extracting...'}</p>
                        </div>
                    </div>
                </div>
                <div class="flex gap-4 pt-6 border-t border-slate-50">
                    <button class="flex-1 px-6 py-4 text-[11px] font-black uppercase tracking-[0.2em] text-blue-600 bg-blue-50 hover:bg-blue-600 hover:text-white rounded-2xl transition-all shadow-sm" onclick="viewCandidate(${c.id})">Profile</button>
                    <button class="px-6 py-4 text-[11px] font-black uppercase tracking-[0.2em] text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-2xl transition-all" onclick="deleteCandidate(${c.id})">Delete</button>
                </div>
            `;
            list.appendChild(card);
        });
    } catch (e) { console.error(e); }
}

async function loadCandidatesForSelects() {
    try {
        const result = await apiCall('/upload');
        const mSel = document.getElementById('matchCandidateSelect');
        const aSel = document.getElementById('candidateSelect');
        const opts = result.candidates.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
        const def = '<option value="">Select a profile...</option>';
        if (mSel) mSel.innerHTML = def + opts;
        if (aSel) aSel.innerHTML = def + opts;
    } catch (e) {}
}

async function viewCandidate(id) {
    const modal = document.getElementById('detailModal');
    const content = document.getElementById('detailContent');
    modal.classList.add('show');
    content.innerHTML = '<div class="flex items-center justify-center py-24"><div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div></div>';
    try {
        const res = await apiCall(`/upload/${id}`);
        const c = res.candidate;
        const roles = parseJsonArray(c.preferred_roles);
        const skills = parseJsonArray(c.skills);
        content.innerHTML = `
            <div class="mb-14">
                <h2 class="text-4xl font-black text-slate-900 mb-4 tracking-tighter uppercase leading-none text-left">${c.name}</h2>
                <div class="flex flex-wrap gap-4 text-xs font-black text-slate-400 uppercase tracking-widest">
                    <span class="flex items-center gap-2 bg-slate-100 px-4 py-2 rounded-xl text-slate-700 font-bold">YEARS EXP: ${c.experience_years}</span>
                    <span class="flex items-center gap-2 bg-blue-50 px-4 py-2 rounded-xl text-blue-600 font-bold">${roles.join(' • ') || 'N/A'}</span>
                </div>
            </div>
            
            <div class="space-y-14">
                <section>
                    <h3 class="text-[10px] font-black text-slate-300 uppercase tracking-[0.4em] mb-6 text-left">AI Executive Profile</h3>
                    <div class="text-slate-800 text-lg leading-relaxed bg-slate-50 p-10 rounded-[2.5rem] border border-slate-100 font-medium italic shadow-inner text-left">
                        "${c.summary || 'Summary currently processing...'}"
                    </div>
                </section>
                
                <section>
                    <h3 class="text-[10px] font-black text-slate-300 uppercase tracking-[0.4em] mb-6 text-left">Skill Infrastructure</h3>
                    <div class="flex flex-wrap gap-3">
                        ${skills.map(s => `<span class="px-6 py-4 bg-white border border-slate-200 text-slate-800 rounded-2xl text-xs font-bold uppercase tracking-tight hover:border-blue-500 hover:text-blue-600 transition-all cursor-default shadow-sm hover:shadow-lg">${s}</span>`).join('') || '<span class="text-slate-300 italic text-left">No skills extracted</span>'}
                    </div>
                </section>
            </div>
        `;
    } catch (e) { content.innerHTML = `<div class="p-8 bg-red-50 text-red-700 rounded-3xl border border-red-200 font-bold uppercase tracking-tight">Error: ${e.message}</div>`; }
}

async function deleteCandidate(id) {
    if (!confirm('Permanently remove this profile?')) return;
    try {
        await apiCall(`/upload/${id}`, 'DELETE');
        loadCandidates();
    } catch (e) { alert(e.message); }
}

// ==================== Matching & Analysis ====================

document.getElementById('findJobsBtn').onclick = async () => {
    const id = document.getElementById('matchCandidateSelect').value;
    if (!id) return showStatus('Please select a profile to match', 'error', 'matchStatus');
    
    showStatus('Scanning Adzuna market matches...', 'loading', 'matchStatus');
    const list = document.getElementById('jobMatchesList');
    list.innerHTML = '<div class="flex items-center justify-center py-20"><div class="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div></div>';
    
    try {
        const res = await apiCall(`/analyze/candidate/${id}/match-jobs`);
        list.innerHTML = '';
        if (!res.matches || res.matches.length === 0) {
            list.innerHTML = '<div class="text-center py-24 bg-slate-50 rounded-[2.5rem] border border-dashed border-slate-200"><p class="text-slate-400 font-black uppercase tracking-widest text-[10px]">No live market matches detected</p></div>';
        } else {
            res.matches.forEach((m, idx) => {
                const colorClass = getScoreColorClass(m.match_score);
                const item = document.createElement('div');
                item.className = 'bg-white rounded-[2rem] border border-slate-200 p-8 flex flex-col sm:flex-row sm:items-center justify-between gap-8 hover:shadow-2xl transition-all group animate-entry';
                item.style.animationDelay = `${idx * 0.1}s`;
                item.innerHTML = `
                    <div class="flex-1 text-left">
                        <h4 class="text-xl font-black text-slate-900 mb-2 tracking-tight group-hover:text-blue-600 transition-colors uppercase">${m.job_title}</h4>
                        <div class="flex items-center gap-4 text-xs font-black uppercase tracking-widest">
                            <span class="text-blue-600 font-bold">${m.company}</span>
                            <span class="text-slate-300 font-normal">|</span>
                            <span class="text-slate-500 font-bold">${m.location || 'Remote'}</span>
                        </div>
                    </div>
                    <div class="flex items-center gap-10">
                        <div class="px-5 py-3 rounded-2xl border-2 text-xs font-black tracking-widest ${colorClass} shadow-sm">
                            ${m.match_score}% MATCH
                        </div>
                        <a href="${m.url}" target="_blank" class="inline-flex items-center px-8 py-4 bg-slate-900 text-white text-[10px] font-black uppercase tracking-[0.2em] rounded-2xl hover:bg-blue-600 transition-all shadow-lg">
                            Apply ↗
                        </a>
                    </div>
                `;
                list.appendChild(item);
            });
        }
        showStatus('Market search successful!', 'success', 'matchStatus');
    } catch (e) { 
        list.innerHTML = `<div class="p-6 bg-red-50 text-red-700 rounded-2xl border border-red-200 font-bold uppercase text-left">Error: ${e.message}</div>`; 
    }
};

document.getElementById('analyzeBtn').onclick = async () => {
    const id = document.getElementById('candidateSelect').value;
    const desc = document.getElementById('jobDescription').value;
    if (!id || !desc) return showStatus('Profile and Job Description required', 'error', 'analysisStatus');
    
    showStatus('Deep AI compatibility engine starting...', 'loading', 'analysisStatus');
    try {
        const res = await apiCall(`/analyze/candidate/${id}/details`, 'POST', { job_description: desc });
        showStatus('Analysis Complete!', 'success', 'analysisStatus');
        viewResult(res.analysis.id);
    } catch (e) { showStatus(e.message, 'error', 'analysisStatus'); }
};

async function loadResults() {
    try {
        const res = await apiCall('/results');
        const list = document.getElementById('resultsList');
        list.innerHTML = '';
        res.results.forEach((a, i) => {
            const colorClass = getScoreColorClass(a.overall_score);
            const item = document.createElement('div');
            item.className = 'bg-white rounded-[1.5rem] p-5 border border-slate-200 flex items-center justify-between group hover:shadow-xl transition-all animate-entry shadow-sm';
            item.style.animationDelay = `${i * 0.05}s`;
            item.innerHTML = `
                <div class="flex items-center gap-6 text-left">
                    <div class="w-16 h-16 rounded-[1.25rem] ${colorClass} flex items-center justify-center font-black text-sm border shadow-sm group-hover:scale-105 transition-transform">
                        ${a.overall_score}%
                    </div>
                    <div>
                        <div class="text-xs font-black text-slate-900 mb-1 uppercase tracking-widest">Report #${a.id}</div>
                        <div class="text-[10px] text-slate-400 font-bold uppercase tracking-widest">${new Date(a.created_at).toLocaleDateString()}</div>
                    </div>
                </div>
                <button class="px-6 py-3 text-[10px] font-black uppercase tracking-[0.2em] text-slate-500 bg-slate-50 border border-slate-200 rounded-2xl hover:bg-slate-900 hover:text-white transition-all" onclick="viewResult(${a.id})">Open Report</button>
            `;
            list.appendChild(item);
        });
    } catch (e) {}
}

async function viewResult(id) {
    const modal = document.getElementById('detailModal');
    const content = document.getElementById('detailContent');
    modal.classList.add('show');
    try {
        const res = await apiCall(`/results/${id}`);
        const a = res.result;
        const colorClass = getScoreColorClass(a.overall_score);
        
        content.innerHTML = `
            <div class="flex items-center justify-between mb-16">
                <h2 class="text-3xl font-black text-slate-900 tracking-tighter uppercase text-left">Compatibility Analysis</h2>
                <div class="px-8 py-4 rounded-[1.5rem] border-2 ${colorClass} text-3xl font-black tracking-tighter shadow-sm">
                    ${a.overall_score}%
                </div>
            </div>
            
            <div class="space-y-16">
                <section>
                    <h3 class="text-xs font-black text-slate-400 uppercase tracking-[0.3em] mb-6 text-left">Identified Skill Gaps</h3>
                    <div class="flex flex-wrap gap-2">
                        ${parseJsonArray(a.missing_skills).map(s => `<span class="px-5 py-3 bg-red-50 text-red-600 border border-red-100 rounded-xl text-[10px] font-black uppercase tracking-tight">${s}</span>`).join('') || '<span class="text-slate-300 font-black uppercase tracking-widest text-[10px]">Perfect skill alignment detected</span>'}
                    </div>
                </section>
                
                <section>
                    <h3 class="text-xs font-black text-slate-400 uppercase tracking-[0.3em] mb-6 text-left">AI Strategy & Recommendations</h3>
                    <ul class="space-y-4 text-left">
                        ${parseJsonArray(a.recommendations).map(r => `<li class="flex items-start gap-4 text-slate-700 text-sm font-bold leading-relaxed bg-slate-50 p-6 rounded-2xl border border-slate-100 shadow-sm">${r}</li>`).join('') || '<li class="text-slate-400 italic text-sm">No specific strategic advice needed.</li>'}
                    </ul>
                </section>
                
                <section>
                    <h3 class="text-xs font-black text-slate-400 uppercase tracking-[0.3em] mb-6 text-left">Deep Profile Insights</h3>
                    <div class="text-slate-700 text-sm font-bold leading-relaxed bg-blue-50/50 p-10 rounded-[2.5rem] border border-blue-100 italic whitespace-pre-wrap shadow-inner text-left">
                        "${a.ai_insights}"
                    </div>
                </section>
            </div>
        `;
    } catch (e) { content.innerHTML = `<div class="p-6 bg-red-50 text-red-700 rounded-2xl border border-red-200 font-bold uppercase text-left">Error: ${e.message}</div>`; }
}

// ==================== Initialize ====================
const closeBtn = document.querySelector('.close');
if (closeBtn) {
    closeBtn.onclick = () => document.getElementById('detailModal').classList.remove('show');
}
window.onclick = (e) => { 
    const modal = document.getElementById('detailModal');
    if (e.target === modal) modal.classList.remove('show'); 
};

loadCandidates();
