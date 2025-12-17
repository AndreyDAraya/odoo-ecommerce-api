from odoo import models, fields, api, _

class KycConfig(models.Model):
    _name = 'kyc.config'
    _description = 'KYC Configuration'
    _rec_name = 'id'

    semilla_commitment_text = fields.Html(
        string=_('Semilla Values and Commitment'),
        translate=True,
        required=True,
        default="""
            <p>At Semilla, we are committed to transparency, innovation, and sustainable
            development. Our investors are strategic partners who share our vision
            of creating a better future.</p>
            <p>By accepting these values, you commit to maintaining the highest standards
            of professional ethics.</p>
        """
    )

    confidentiality_agreement_text = fields.Html(
        string=_('Confidentiality Agreement'),
        translate=True,
        required=True,
        default="""
            <p>This agreement protects private information shared between you and Semilla.
            All information related to investment projects must be kept confidential.</p>
            <p>Non-compliance may result in legal actions.</p>
        """
    )

    @api.model
    def kyc_get_config(self):
        config = self.search([], limit=1)
        if not config:
            config = self.create({})
        return config
