def generate_outreach_message(client, tone='friendly', message_type='email'):
    business_name = client.get('business_name', 'Your Business')
    weakness = client.get('weakness', 'online presence')
    profit_score = client.get('profit_score', 75)
    
    templates = {
        'friendly': {
            'email': f"""Subject: Quick Win for {business_name}

Hi there,

I came across {business_name} while researching businesses in your industry, and I was impressed by what you're doing!

I noticed one area where you could see significant improvement: {weakness.lower()}. Based on my analysis, addressing this could increase your customer acquisition by up to {profit_score}%.

I specialize in helping businesses like yours overcome these challenges. Would you be open to a quick 15-minute call this week to discuss how we can help you grow?

Looking forward to connecting!

Best regards,
[Your Name]""",
            'dm': f"""Hi! I noticed {business_name} and love what you're doing. Quick question - have you thought about improving your {weakness.lower()}? I help businesses increase their reach by {profit_score}% on average. Would love to chat if you're interested! 🚀""",
        },
        'expert': {
            'email': f"""Subject: Revenue Opportunity Analysis for {business_name}

Dear {business_name} Team,

I conducted a competitive analysis of businesses in your sector and identified a significant opportunity for {business_name}.

Key Finding: {weakness}

Estimated ROI: {profit_score}% increase in customer acquisition
Timeline: 30-60 days to implementation

I've helped similar businesses overcome this exact challenge. Would you be interested in a detailed audit and implementation plan?

I'm available for a strategy session this week.

Professional regards,
[Your Name]
[Your Title]""",
            'dm': f"""Hi, I completed an analysis of {business_name} and identified a {profit_score}% growth opportunity. Your main bottleneck: {weakness.lower()}. I specialize in solving this. Interested in a 10-min strategy call?""",
        },
        'bold': {
            'email': f"""Subject: You're Leaving Money on the Table - {business_name}

Let me be direct:

{weakness} is costing {business_name} customers every single day.

I analyzed your business and estimate you're missing out on {profit_score}% more revenue. That's thousands of dollars monthly.

I fix this exact problem for businesses like yours. Most clients see results within 30 days.

Are you ready to stop leaving money on the table?

Reply "YES" for a free strategy session this week.

Sincerely,
[Your Name]""",
            'dm': f"""Straight talk: {weakness.lower()} is costing you customers. I can fix it and boost your revenue by ~{profit_score}%. Want to discuss? I have 2 slots open this week. 💰""",
        }
    }
    
    return templates.get(tone, templates['friendly']).get(message_type, templates['friendly']['email'])

def generate_report_pdf(client):
    """Generate a professional PDF report for a client with AI analysis"""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib import colors
        import io
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#ff6b35'),
            spaceAfter=30,
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#004e89'),
            spaceAfter=12,
        )
        
        business_name = client.get('business_name', 'Business')
        rating = client.get('rating', 0)
        website = client.get('website', 'Not available')
        phone = client.get('phone', 'Not available')
        email = client.get('email', 'Not available')
        address = client.get('address', 'Not available')
        profit_score = client.get('profit_score', 0)
        urgency = client.get('urgency', 'Medium')
        weakness = client.get('weakness', 'No specific weakness identified')
        
        story.append(Paragraph(f"AI Lead Analysis Report", title_style))
        story.append(Paragraph(f"<b>{business_name}</b>", styles['Heading1']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("Business Overview", heading_style))
        overview_data = [
            ['Rating:', f'{rating} stars' if rating else 'N/A'],
            ['Website:', website],
            ['Phone:', phone],
            ['Email:', email],
            ['Address:', address],
        ]
        overview_table = Table(overview_data, colWidths=[1.5*inch, 4.5*inch])
        overview_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#004e89')),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(overview_table)
        story.append(Spacer(1, 0.3*inch))
        
        story.append(Paragraph("AI Analysis & Opportunity Score", heading_style))
        score_color = colors.red if profit_score >= 60 else (colors.orange if profit_score >= 40 else colors.green)
        score_label = "HOT PROSPECT" if profit_score >= 60 else ("HIGH VALUE" if profit_score >= 40 else "GOOD PROSPECT")
        
        analysis_data = [
            ['Profit Score:', f'{profit_score}/100'],
            ['Classification:', score_label],
            ['Urgency Level:', urgency],
            ['Identified Weaknesses:', weakness],
        ]
        analysis_table = Table(analysis_data, colWidths=[1.5*inch, 4.5*inch])
        analysis_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#004e89')),
            ('TEXTCOLOR', (1, 1), (1, 1), score_color),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(analysis_table)
        story.append(Spacer(1, 0.3*inch))
        
        story.append(Paragraph("Recommended Action", heading_style))
        action_text = f"""Based on the AI analysis, this business has a profit score of {profit_score}/100, 
        indicating {'strong' if profit_score >= 60 else 'moderate' if profit_score >= 40 else 'good'} potential 
        for engagement. The identified weakness ({weakness}) presents a clear opportunity to offer value-added 
        services. Recommended approach: direct outreach focusing on the specific pain points identified."""
        story.append(Paragraph(action_text, styles['BodyText']))
        story.append(Spacer(1, 0.3*inch))
        
        story.append(Paragraph("Next Steps", heading_style))
        next_steps = [
            "1. Review the identified weaknesses and prepare a tailored solution",
            "2. Craft a personalized outreach message addressing their specific pain points",
            "3. Schedule a discovery call to discuss their business challenges",
            "4. Present a customized proposal based on their needs",
            "5. Follow up consistently based on their response and interest level"
        ]
        for step in next_steps:
            story.append(Paragraph(step, styles['BodyText']))
            story.append(Spacer(1, 0.1*inch))
        
        doc.build(story)
        buffer.seek(0)
        return buffer
        
    except ImportError:
        return None
