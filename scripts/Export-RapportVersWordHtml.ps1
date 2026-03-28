#Requires -Version 5.1
<#
.SYNOPSIS
  Convertit RAPPORT_TranspoBot_GLSi_L3.md en HTML optimisé pour Microsoft Word.
  Usage : .\Export-RapportVersWordHtml.ps1
  Puis dans Word : Fichier > Ouvrir > choisir le .html > Fichier > Enregistrer sous > .docx
  Table des matières : onglet Références > Table des matières > Automatique (les Titres 1-3 sont reconnus).
#>
$ErrorActionPreference = "Stop"
# Dossier projet (parent de scripts/)
$root = Split-Path $PSScriptRoot -Parent
if (-not (Test-Path (Join-Path $root "RAPPORT_TranspoBot_GLSi_L3.md"))) {
    $root = (Get-Location).Path
}
$mdPath = Join-Path $root "RAPPORT_TranspoBot_GLSi_L3.md"
$outPath = Join-Path $root "RAPPORT_TranspoBot_GLSi_L3_Word.html"

if (-not (Test-Path $mdPath)) {
    Write-Error "Fichier introuvable : $mdPath"
}

function Encode-Html([string]$s) {
    if ($null -eq $s) { return "" }
    return [System.Net.WebUtility]::HtmlEncode($s)
}

function Inline-Format([string]$s) {
    if ($null -eq $s) { return "" }
    $raw = $s
    $parts = [regex]::Split($raw, '(\*\*[^*]+\*\*)')
    $sb = New-Object System.Text.StringBuilder
    foreach ($p in $parts) {
        if ($p -match '^\*\*(.+)\*\*$') {
            [void]$sb.Append("<strong>$(Encode-Html $Matches[1])</strong>")
        } else {
            [void]$sb.Append((Encode-Html $p))
        }
    }
    return $sb.ToString()
}

$utf8 = New-Object System.Text.UTF8Encoding $false
$lines = [System.IO.File]::ReadAllLines($mdPath, $utf8)

$sbHtml = New-Object System.Text.StringBuilder
[void]$sbHtml.AppendLine('<!DOCTYPE html>')
[void]$sbHtml.AppendLine('<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" lang="fr">')
[void]$sbHtml.AppendLine('<head>')
[void]$sbHtml.AppendLine('<meta charset="utf-8">')
[void]$sbHtml.AppendLine('<meta name="ProgId" content="Word.Document">')
[void]$sbHtml.AppendLine('<meta name="Generator" content="TranspoBot Export">')
[void]$sbHtml.AppendLine('<title>Rapport TranspoBot GLSi L3 ESP/UCAD</title>')
[void]$sbHtml.AppendLine('<style>')
[void]$sbHtml.AppendLine('body { font-family: "Segoe UI", Calibri, Arial, sans-serif; font-size: 11pt; line-height: 1.35; max-width: 19cm; margin: 2cm auto; color: #222; }')
[void]$sbHtml.AppendLine('h1 { font-size: 18pt; color: #1a56db; margin-top: 24pt; page-break-after: avoid; }')
[void]$sbHtml.AppendLine('h2 { font-size: 14pt; color: #1e40af; margin-top: 18pt; page-break-after: avoid; }')
[void]$sbHtml.AppendLine('h3 { font-size: 12pt; margin-top: 14pt; page-break-after: avoid; }')
[void]$sbHtml.AppendLine('p { margin: 6pt 0; text-align: justify; }')
[void]$sbHtml.AppendLine('table { border-collapse: collapse; width: 100%; margin: 10pt 0; font-size: 10pt; }')
[void]$sbHtml.AppendLine('th, td { border: 1px solid #ccc; padding: 4pt 6pt; vertical-align: top; }')
[void]$sbHtml.AppendLine('th { background: #eff6ff; }')
[void]$sbHtml.AppendLine('ul { margin: 6pt 0 6pt 18pt; }')
[void]$sbHtml.AppendLine('li { margin: 3pt 0; }')
[void]$sbHtml.AppendLine('pre { background: #f8fafc; border: 1px solid #e2e8f0; padding: 8pt; font-size: 9pt; white-space: pre-wrap; }')
[void]$sbHtml.AppendLine('code { font-family: Consolas, monospace; font-size: 9.5pt; }')
[void]$sbHtml.AppendLine('.cover { text-align: center; margin-bottom: 36pt; page-break-after: always; }')
[void]$sbHtml.AppendLine('.cover .doctitle { font-size: 22pt; font-weight: bold; color: #1a56db; margin: 24pt 0; }')
[void]$sbHtml.AppendLine('.cover .subtitle { font-size: 14pt; margin: 12pt 0; }')
[void]$sbHtml.AppendLine('.cover .meta { font-size: 11pt; text-align: left; margin: 24pt auto; max-width: 14cm; }')
[void]$sbHtml.AppendLine('.toc-note { background: #fffbeb; border: 1px solid #fcd34d; padding: 10pt; margin: 12pt 0; font-size: 10pt; }')
[void]$sbHtml.AppendLine('.section-break { page-break-before: always; }')
[void]$sbHtml.AppendLine('hr { border: none; border-top: 1px solid #ddd; margin: 16pt 0; }')
[void]$sbHtml.AppendLine('@media print { body { max-width: 100%; } }')
[void]$sbHtml.AppendLine('</style>')
[void]$sbHtml.AppendLine('</head><body>')

$inCode = $false
$tableBuffer = New-Object System.Collections.ArrayList
$firstH1 = $true
$docTitle = ""
$coverDone = $false
$subTitleMd = $null
$i = 0

function Flush-Table($buf, $sb) {
    if ($buf.Count -eq 0) { return }
    $rows = @($buf)
    [void]$sb.AppendLine('<table>')
    $headerDone = $false
    foreach ($row in $rows) {
        if ($row -match '^\|\s*:?-{3,}') { continue } # ligne séparateur Markdown
        $cells = $row.Trim('|').Split('|') | ForEach-Object { $_.Trim() }
        if (-not $headerDone) {
            [void]$sb.AppendLine('<thead><tr>')
            foreach ($c in $cells) { [void]$sb.AppendLine("<th>$(Inline-Format $c)</th>") }
            [void]$sb.AppendLine('</tr></thead><tbody>')
            $headerDone = $true
        } else {
            [void]$sb.AppendLine('<tr>')
            foreach ($c in $cells) { [void]$sb.AppendLine("<td>$(Inline-Format $c)</td>") }
            [void]$sb.AppendLine('</tr>')
        }
    }
    [void]$sb.AppendLine('</tbody></table>')
    $buf.Clear()
}

foreach ($line in $lines) {
    $i++
    if ($line -match '^```') {
        if ($inCode) {
            [void]$sbHtml.AppendLine('</pre>')
            $inCode = $false
        } else {
            Flush-Table $tableBuffer $sbHtml
            [void]$sbHtml.AppendLine('<pre>')
            $inCode = $true
        }
        continue
    }
    if ($inCode) {
        [void]$sbHtml.AppendLine((Encode-Html $line))
        continue
    }

    if ($line -match '^\|') {
        [void]$tableBuffer.Add($line)
        continue
    } else {
        Flush-Table $tableBuffer $sbHtml
    }

    if ($line -match '^---\s*$') {
        if (-not $coverDone) { continue }
        [void]$sbHtml.AppendLine('<hr/>')
        continue
    }

    if ($line -match '^#\s+(.+)$' -and -not $coverDone) {
        $docTitle = $Matches[1]
        continue
    }

    if ($line -match '^\*\*(.+)\*\*\s*$' -and -not $coverDone) {
        $subTitleMd = $Matches[1]
        continue
    }

    if ($line -match '^##\s+(.+)$') {
        $t = $Matches[1]
        if ($t -match '^Page de garde') {
            $coverDone = $true
            [void]$sbHtml.AppendLine('<div class="cover">')
            [void]$sbHtml.AppendLine('<p class="doctitle">' + (Encode-Html $docTitle) + '</p>')
            if ($subTitleMd) {
                [void]$sbHtml.AppendLine('<p class="subtitle"><strong>' + (Encode-Html $subTitleMd) + '</strong></p>')
            }
            [void]$sbHtml.AppendLine('<p class="subtitle">Rapport de projet &mdash; Licence 3 GLSi &mdash; ESP / UCAD Dakar</p>')
            [void]$sbHtml.AppendLine('<div class="meta">')
            [void]$sbHtml.AppendLine('<p><strong>Encadrant :</strong> Pr. Ahmath Bamba MBACK&#201;</p>')
            [void]$sbHtml.AppendLine('<p><strong>Ann&#233;e universitaire :</strong> 2025 &mdash; 2026</p>')
            [void]$sbHtml.AppendLine('<p><em>Noms des &#233;tudiants et signatures : &#224; compl&#233;ter avant rendu.</em></p>')
            [void]$sbHtml.AppendLine('</div></div>')
            continue
        }
        if ($t -match '^Table des matières') {
            [void]$sbHtml.AppendLine('<div class="toc-note">')
            [void]$sbHtml.AppendLine('<strong>Table des mati&#232;res automatique (Word) :</strong> apr&#232;s ouverture de ce fichier dans Microsoft Word, placez le curseur o&#249; vous souhaitez la table ; menu <em>R&#233;f&#233;rences</em> &gt; <em>Table des mati&#232;res</em> &gt; choisir un style automatique. Word d&#233;tecte les styles <strong>Titre 1</strong>, <strong>Titre 2</strong>, <strong>Titre 3</strong> (ci-dessous mapp&#233;s depuis les ## et ###). Puis <em>Actualiser la table</em> si vous modifiez les titres.')
            [void]$sbHtml.AppendLine('</div>')
            continue
        }
        $cls = if ($firstH1) { $firstH1 = $false; "" } else { " class=`"section-break`"" }
        [void]$sbHtml.AppendLine("<h1$cls>$(Inline-Format $t)</h1>")
        continue
    }

    if ($line -match '^###\s+(.+)$') {
        [void]$sbHtml.AppendLine("<h2>$(Inline-Format $Matches[1])</h2>")
        continue
    }

    if ($line -match '^####\s+(.+)$') {
        [void]$sbHtml.AppendLine("<h3>$(Inline-Format $Matches[1])</h3>")
        continue
    }

    if ($line -match '^[\s]*[-*]\s+(.+)$') {
        [void]$sbHtml.AppendLine("<ul><li>$(Inline-Format $Matches[1])</li></ul>")
        continue
    }

    if ($line -match '^\d+\.\s+(.+)$') {
        [void]$sbHtml.AppendLine("<p style='margin-left:12pt;'>$(Inline-Format $line)</p>")
        continue
    }

    if ([string]::IsNullOrWhiteSpace($line)) {
        [void]$sbHtml.AppendLine('')
        continue
    }

    [void]$sbHtml.AppendLine("<p>$(Inline-Format $line)</p>")
}

Flush-Table $tableBuffer $sbHtml
[void]$sbHtml.AppendLine('</body></html>')

$utf8 = New-Object System.Text.UTF8Encoding $true
[System.IO.File]::WriteAllText($outPath, $sbHtml.ToString(), $utf8)
Write-Host "Fichier généré : $outPath"
