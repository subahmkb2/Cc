import logging
import time
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ⚠️ EDUCATIONAL PURPOSE ONLY - PAYMENT PROCESSING CONCEPTS DEMO
# Bot Token and Admin ID
BOT_TOKEN = "7986542974:AAGSj6EsSVHyJrY4sHNIaNrQr3Jm4Ld8F1w"
ADMIN_USER_ID = 7896890222

class EducationalPaymentBot:
    def __init__(self):
        self.setup_logging()
        self.rate_limit_delay = 20
        self.user_last_request = {}
        self.test_results = []
        
    def setup_logging(self):
        logging.basicConfig(
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            level=logging.INFO
        )
        self.logger = logging.getLogger(__name__)
    
    def check_rate_limit(self, user_id):
        """Educational rate limiting demonstration"""
        current_time = time.time()
        last_request = self.user_last_request.get(user_id, 0)
        
        if current_time - last_request < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - (current_time - last_request)
            return False, wait_time
        
        self.user_last_request[user_id] = current_time
        return True, 0
    
    def validate_card_format(self, card_data):
        """Educational card format validation"""
        try:
            parts = card_data.split('|')
            if len(parts) != 4:
                return False, "Invalid format. Use: card_number|MM|YY|CVV"
            
            card_number, month, year, cvv = parts
            
            # Basic format checks (educational)
            if not card_number.isdigit() or not (13 <= len(card_number) <= 19):
                return False, "Invalid card number format"
            
            if not month.isdigit() or not (1 <= int(month) <= 12):
                return False, "Invalid expiry month"
                
            if not year.isdigit() or len(year) != 2:
                return False, "Invalid expiry year"
                
            if not cvv.isdigit() or len(cvv) not in [3, 4]:
                return False, "Invalid CVV"
                
            return True, "Format valid"
            
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def simulate_gateway_response(self, card_data):
        """Educational payment gateway simulation"""
        parts = card_data.split('|')
        card_number = parts[0]
        
        # Simulate different responses based on card number patterns
        if card_number.startswith('4'):
            card_type = "VISA"
            bank = "VISA INTERNATIONAL"
            country = "UNITED STATES"
        elif card_number.startswith('5'):
            card_type = "MASTERCARD"
            bank = "MASTERCARD BANK"
            country = "UNITED STATES"
        elif card_number.startswith('3'):
            card_type = "AMEX"
            bank = "AMERICAN EXPRESS"
            country = "UNITED STATES"
        else:
            card_type = "UNKNOWN"
            bank = "UNKNOWN BANK"
            country = "INTERNATIONAL"
        
        # Simulate different gateway responses (educational)
        responses = [
            {"status": "success", "message": "Transaction approved", "code": "100"},
            {"status": "declined", "message": "Insufficient funds", "code": "201"},
            {"status": "declined", "message": "Card expired", "code": "202"},
            {"status": "declined", "message": "Invalid CVV", "code": "203"},
            {"status": "error", "message": "Processing error", "code": "301"},
            {"status": "declined", "message": "Rate limit exceeded", "code": "429"},
        ]
        
        # Weighted random selection (more declines for education)
        weights = [30, 20, 15, 15, 10, 10]  # 30% success, 70% various issues
        response = random.choices(responses, weights=weights)[0]
        
        return {
            "status": response["status"],
            "message": response["message"],
            "code": response["code"],
            "card_type": card_type,
            "bank": bank,
            "country": country,
            "time_taken": f"{random.uniform(1.5, 5.0):.2f} seconds",
            "timestamp": datetime.now().strftime("%I:%M %P")
        }
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start command handler"""
        user_id = update.effective_user.id
        
        welcome_text = """
🤖 *Educational Payment Processor Bot*

⚠️ *FOR EDUCATIONAL PURPOSES ONLY*
This bot demonstrates payment processing concepts using simulated data.

*Available Commands:*
/start - Show this message
/check [card] - Test card format (educational)
/stats - Show test statistics (admin)
/help - Show help information

*Card Format:* `card_number|MM|YY|CVV`
*Example:* `/check 4111111111111111|12|25|123`

🔒 *This is a simulation only - No real payments are processed*
        """
        
        await update.message.reply_text(welcome_text, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help command handler"""
        help_text = """
📖 *Educational Bot Help*

*Purpose:* 
Learn about payment gateway integration concepts

*Usage:*
1. Use `/check` command with test card data
2. Bot simulates payment gateway responses
3. Learn about different response types

*Example:*
`/check 5111111111111118|03|26|456`

*Response Types:*
✅ Approved - Transaction successful
❌ Declined - Various decline reasons
⚠️ Error - Processing errors

*Note:* Uses random responses for educational demonstration
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def check_card(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Educational card checking simulation"""
        user_id = update.effective_user.id
        
        if not context.args:
            await update.message.reply_text(
                "❌ Please provide card data in format: `/check card_number|MM|YY|CVV`",
                parse_mode='Markdown'
            )
            return
        
        card_data = ' '.join(context.args)
        
        # Check rate limit
        can_proceed, wait_time = self.check_rate_limit(user_id)
        if not can_proceed:
            await update.message.reply_text(
                f"⏳ Rate limit: Please wait {wait_time:.1f} seconds before next request",
                parse_mode='Markdown'
            )
            return
        
        # Validate format
        is_valid, validation_msg = self.validate_card_format(card_data)
        if not is_valid:
            await update.message.reply_text(f"❌ {validation_msg}")
            return
        
        # Show processing message
        processing_msg = await update.message.reply_text("🔄 Processing card information...")
        
        # Simulate processing time
        time.sleep(2)
        
        # Get simulated response
        result = self.simulate_gateway_response(card_data)
        
        # Format response message
        status_icon = "✅" if result["status"] == "success" else "❌" if result["status"] == "declined" else "⚠️"
        
        response_text = f"""
{status_icon} *Payment Gateway Response*

*Status:* {result["status"].upper()}
*Message:* {result["message"]}
*Response Code:* {result["code"]}

*Card Info:*
- Type: {result["card_type"]}
- Bank: {result["bank"]}
- Country: {result["country"]}

*Processing:*
- Time: {result["time_taken"]}
- Timestamp: {result["timestamp"]}

🔒 *Simulated Response - Educational Purpose Only*
        """
        
        # Update the processing message with final result
        await context.bot.edit_message_text(
            chat_id=processing_msg.chat_id,
            message_id=processing_msg.message_id,
            text=response_text,
            parse_mode='Markdown'
        )
        
        # Log the test for statistics
        self.test_results.append({
            "user_id": user_id,
            "timestamp": datetime.now(),
            "status": result["status"],
            "card_data": card_data[:8] + "****"  # Only store first 8 digits for privacy
        })
        
        # Notify admin of new test
        if user_id != ADMIN_USER_ID:
            admin_notification = f"👤 User {user_id} performed test\nStatus: {result['status']}\nCard: {card_data[:8]}****"
            try:
                await context.bot.send_message(chat_id=ADMIN_USER_ID, text=admin_notification)
            except Exception as e:
                self.logger.error(f"Failed to notify admin: {e}")
    
    async def show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show statistics (admin only)"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_USER_ID:
            await update.message.reply_text("❌ Access denied. Admin only feature.")
            return
        
        total_tests = len(self.test_results)
        success_count = len([r for r in self.test_results if r["status"] == "success"])
        decline_count = len([r for r in self.test_results if r["status"] == "declined"])
        error_count = len([r for r in self.test_results if r["status"] == "error"])
        
        # Get unique users
        unique_users = len(set(r["user_id"] for r in self.test_results))
        
        stats_text = f"""
📊 *Bot Statistics* (Admin)

*Total Tests:* {total_tests}
*Unique Users:* {unique_users}
*Success Rate:* {(success_count/total_tests*100) if total_tests > 0 else 0:.1f}%

*Breakdown:*
✅ Successful: {success_count}
❌ Declined: {decline_count}
⚠️ Errors: {error_count}

*Recent Activity:*
"""
        
        # Show last 10 tests
        recent_tests = self.test_results[-10:] if len(self.test_results) > 10 else self.test_results
        for test in recent_tests:
            status_icon = "✅" if test["status"] == "success" else "❌" if test["status"] == "declined" else "⚠️"
            stats_text += f"\n{status_icon} {test['timestamp'].strftime('%m/%d %H:%M')} | User: {test['user_id']} | Card: {test['card_data']}"
        
        await update.message.reply_text(stats_text, parse_mode='Markdown')
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle regular messages"""
        await update.message.reply_text(
            "🤖 Use /check command to test card format validation\n"
            "Use /help for more information"
        )
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        self.logger.error(f"Update {update} caused error {context.error}")

def main():
    """Start the bot"""
    bot = EducationalPaymentBot()
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", bot.start_command))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(CommandHandler("check", bot.check_card))
    application.add_handler(CommandHandler("stats", bot.show_stats))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, bot.handle_message))
    
    # Add error handler
    application.add_error_handler(bot.error_handler)
    
    # Start bot
    print("🤖 Wizard Payment Bot Started...")
    print(f"🔧 Bot Token: {BOT_TOKEN}")
    print(f"👤 Admin ID: {ADMIN_USER_ID}")
    print("DEV - https://t.me/BLAZE_X_007")
    print("🚀 Bot is now running...")
    
    try:
        application.run_polling()
    except Exception as e:
        print(f"❌ Bot failed to start: {e}")
        print("💡 Please check your bot token and internet connection")

if __name__ == "__main__":
    main()