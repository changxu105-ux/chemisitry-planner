/**
 * Handles the "Copy to Clipboard" functionality for the date itinerary.
 * Extracts text content from the DOM and formats it for plain-text sharing.
 */
function copyItinerary() {
    try {
        const themeElement = document.getElementById('plan-theme');
        const charmElement = document.getElementById('plan-charm');
        const itineraryContent = document.getElementById('itinerary-content');
        const whyBox = document.querySelector('.why-plan-box p');
        const copyBtn = document.querySelector('.copy-btn');

        if (!themeElement || !itineraryContent || !whyBox || !copyBtn) {
            throw new Error("Required DOM elements for copying were not found.");
        }

        const theme = themeElement.innerText;
        const charm = charmElement.innerText;

        const matchValueEl = document.querySelector('#match-score .stat-value');
        const chemistryValueEl = document.querySelector('#chemistry-score .stat-value');
        const personaEl = document.querySelector('#couple-persona .stat-persona');
        const statsLine = (matchValueEl && chemistryValueEl && personaEl)
            ? `💞 Match: ${matchValueEl.innerText} | Chemistry: ${chemistryValueEl.innerText} — ${personaEl.innerText}\n\n`
            : '';

        const activities = Array.from(itineraryContent.querySelectorAll('.activity-card')).map(card => {
            const h3 = card.querySelector('h3');
            const p = card.querySelectorAll('p')[0];

            if (!h3 || !p) return '';

            const title = h3.innerText.replace(/^(\d+)\s*/, 'Stop $1: ');
            const details = p.innerText;
            return `• ${title}\n  ${details}`;
        }).filter(text => text !== '').join('\n\n');

        const why = whyBox.innerText;

        const fullText = `📅 DATE PLAN: ${theme}\n${charm}\n\n${statsLine}ITINERARY:\n${activities}\n\nWHY THIS WORKS:\n${why}`;

        navigator.clipboard.writeText(fullText).then(() => {
            const originalText = copyBtn.innerText;
            const originalBackground = copyBtn.style.background;
            
            copyBtn.innerText = '✅ Copied!';
            copyBtn.style.background = '#2e7d32';
            
            setTimeout(() => {
                copyBtn.innerText = originalText;
                copyBtn.style.background = originalBackground || '#4caf50';
            }, 2000);
        }).catch(err => {
            console.error('Could not copy text: ', err);
            alert('Failed to copy. Please select the text manually.');
        });
    } catch (error) {
        console.error('Error constructing copy text:', error);
        alert('An error occurred while trying to copy the plan.');
    }
}